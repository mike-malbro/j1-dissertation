#!/usr/bin/env python3
"""
SIMPLE Working Table Generator
"""

import pandas as pd
from pathlib import Path
from pylatex import Document, Tabular, NoEscape, Command, Package, Table
from pylatex.utils import bold, escape_latex

def create_model_library_table_simple(df: pd.DataFrame) -> str:
    """Create a simple working table"""
    
    # Create document
    doc = Document(document_options=['letterpaper'])
    doc.packages.append(Package('makecell'))
    doc.packages.append(Package('helvet'))
    doc.preamble.append(Command('renewcommand', arguments=[Command('familydefault'), Command('sfdefault')]))
    
    # Create table
    table = Tabular('|p{4cm}|p{1.5cm}|p{1.5cm}|p{4cm}|')
    table.add_hline()
    
    # Header
    header_row = [bold('Model ID'), bold('Index'), bold('Type'), bold('Description')]
    table.add_row(header_row)
    table.add_hline()
    
    # Data rows
    for _, row in df.iterrows():
        data_row = []
        for col in df.columns:
            value = row[col]
            if pd.isna(value):
                wrapped_text = ""
            else:
                text = str(value)
                if len(text) > 20:
                    # Simple wrapping
                    words = text.split()
                    lines = []
                    current_line = []
                    current_length = 0
                    
                    for word in words:
                        if current_length + len(word) + 1 <= 20:
                            current_line.append(word)
                            current_length += len(word) + 1
                        else:
                            if current_line:
                                lines.append(' '.join(current_line))
                            current_line = [word]
                            current_length = len(word)
                    
                    if current_line:
                        lines.append(' '.join(current_line))
                    
                    if len(lines) == 1:
                        wrapped_text = escape_latex(lines[0])
                    else:
                        escaped_lines = [escape_latex(line) for line in lines]
                        separator = ' \\\\ '
                        wrapped_text = f"\\makecell[l]{{{separator.join(escaped_lines)}}}"
                else:
                    wrapped_text = escape_latex(text)
            
            data_row.append(NoEscape(wrapped_text))
        
        table.add_row(data_row)
    
    table.add_hline()
    
    # Add to document
    with doc.create(Table(position='h!')) as table_env:
        table_env.append(Command('centering'))
        table_env.append(table)
        table_env.append(Command('caption', 'Model Library Data'))
    
    # Generate output
    output_dir = Path(__file__).parent / "output"
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / "model_library_table_simple"
    
    # Generate PDF
    doc.generate_pdf(str(output_path), clean_tex=False)
    
    # Generate PNG
    try:
        from pdf2image import convert_from_path
        images = convert_from_path(f"{output_path}.pdf", dpi=300)
        if images:
            images[0].save(f"{output_path}.png", 'PNG')
            return f"{output_path}.png"
    except:
        pass
    
    return f"{output_path}.pdf"

if __name__ == "__main__":
    # Test
    test_data = {
        'ID': ['mo_01_Data Center_DX cooled_without_ASE_1N_homogenous'],
        'Index': ['01'],
        'Prefix': ['mo'],
        'Desc': ['Data Center_DX cooled_without_ASE_1N_homogenous']
    }
    
    df = pd.DataFrame(test_data)
    result = create_model_library_table_simple(df)
    print(f"✅ Simple table created: {result}")
