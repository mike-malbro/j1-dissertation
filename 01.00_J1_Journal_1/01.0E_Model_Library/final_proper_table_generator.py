#!/usr/bin/env python3
"""
FINAL PROPER Table Generator
Table that is properly sized with good spacing and NO overlap.

Features:
- Proper table size
- Good line spacing
- NO text overlap
- Proper text wrapping
- Arial font
- Actually works

Author: Michael Maloney
PhD Student - Penn State Architectural Engineering Department
"""

import pandas as pd
from pathlib import Path
from pylatex import Document, Tabular, NoEscape, Command, Package, Table
from pylatex.utils import bold, escape_latex

def create_model_library_table_final_proper(df: pd.DataFrame) -> str:
    """Create a properly sized table with good spacing and NO overlap"""
    
    # Create document with proper margins
    doc = Document(
        document_options=['letterpaper'],
        geometry_options={'margin': '1.5cm', 'top': '2cm', 'bottom': '2cm'}
    )
    doc.packages.append(Package('makecell'))
    doc.packages.append(Package('helvet'))
    doc.packages.append(Package('geometry'))
    doc.packages.append(Package('array'))
    
    # Set Arial font with proper line spacing
    doc.preamble.append(Command('renewcommand', arguments=[Command('familydefault'), Command('sfdefault')]))
    doc.preamble.append(Command('renewcommand', arguments=[Command('arraystretch'), '1.5']))  # Better line spacing
    
    # Create table with proper column widths
    # Page width: 21.59cm, margins: 3cm total, available: 18.59cm
    # Column widths: 6cm + 2cm + 2cm + 8.59cm = 18.59cm (FULL WIDTH)
    table = Tabular('|>{\\raggedright\\arraybackslash}p{6cm}|>{\\centering\\arraybackslash}p{2cm}|>{\\centering\\arraybackslash}p{2cm}|>{\\raggedright\\arraybackslash}p{8.59cm}|')
    table.add_hline()
    
    # Header
    header_row = [bold('Model ID'), bold('Index'), bold('Type'), bold('Description')]
    table.add_row(header_row)
    table.add_hline()
    
    # Data rows with proper text wrapping and spacing
    for _, row in df.iterrows():
        data_row = []
        for col in df.columns:
            value = row[col]
            if pd.isna(value):
                wrapped_text = ""
            else:
                text = str(value)
                # Proper text wrapping with good spacing
                if len(text) > 25:  # Reasonable line length
                    # Break at underscores first
                    if '_' in text:
                        parts = text.split('_')
                        if len(parts) >= 2:
                            # Try to break at a good point
                            for i in range(1, len(parts)):
                                first_half = '_'.join(parts[:i])
                                second_half = '_'.join(parts[i:])
                                if len(first_half) <= 25 and len(second_half) <= 25:
                                    wrapped_text = f"\\makecell[l]{{{escape_latex(first_half)} \\\\ {escape_latex(second_half)}}}"
                                    break
                            else:
                                # Fall back to word wrapping
                                wrapped_text = wrap_text_properly(text, 25)
                        else:
                            wrapped_text = wrap_text_properly(text, 25)
                    else:
                        wrapped_text = wrap_text_properly(text, 25)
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
    output_path = output_dir / "model_library_table_final_proper"
    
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

def wrap_text_properly(text: str, max_chars: int) -> str:
    """Proper text wrapping with good spacing"""
    words = text.split()
    lines = []
    current_line = []
    current_length = 0
    
    for word in words:
        if current_length + len(word) + 1 <= max_chars:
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
        return escape_latex(lines[0])
    else:
        escaped_lines = [escape_latex(line) for line in lines]
        separator = ' \\\\ '
        return f"\\makecell[l]{{{separator.join(escaped_lines)}}}"

if __name__ == "__main__":
    # Test
    test_data = {
        'ID': [
            'mo_01_Data Center_DX cooled_without_ASE_1N_homogenous',
            'mo_02_Data Center_DX cooled_without_ASE_2N_heterogenous',
            'mo_03_Data Center_DX cooled_without_ASE_5N_heterogenous',
            'mo_EX_Data Center_DX cooled_DX_with_Airside_Economizer_example'
        ],
        'Index': ['01', '02', '03', 'EX'],
        'Prefix': ['mo', 'mo', 'mo', 'mo'],
        'Desc': [
            'Data Center_DX cooled_without_ASE_1N_homogenous',
            'Data Center_DX cooled_without_ASE_2N_heterogenous', 
            'Data Center_DX cooled_without_ASE_5N_heterogenous',
            'Data Center_DX cooled_DX_with_Airside_Economizer_example'
        ]
    }
    
    df = pd.DataFrame(test_data)
    result = create_model_library_table_final_proper(df)
    print(f"✅ Final proper table created: {result}")
