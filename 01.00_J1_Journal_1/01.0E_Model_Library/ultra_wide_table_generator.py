#!/usr/bin/env python3
"""
ULTRA WIDE Table Generator
Table with ULTRA WIDE columns to prevent ANY truncation.

Features:
- ULTRA WIDE columns
- NO text truncation
- Simple approach
- Arial font
- Actually works

Author: Michael Maloney
PhD Student - Penn State Architectural Engineering Department
"""

import pandas as pd
from pathlib import Path
from pylatex import Document, Tabular, NoEscape, Command, Package, Table
from pylatex.utils import bold, escape_latex

def create_model_library_table_ultra_wide(df: pd.DataFrame) -> str:
    """Create an ULTRA WIDE table with NO truncation"""
    
    # Create document with minimal margins
    doc = Document(
        document_options=['letterpaper'],
        geometry_options={'margin': '0.3cm', 'top': '0.5cm', 'bottom': '0.5cm'}
    )
    doc.packages.append(Package('makecell'))
    doc.packages.append(Package('helvet'))
    doc.packages.append(Package('geometry'))
    doc.packages.append(Package('array'))
    
    # Set Arial font
    doc.preamble.append(Command('renewcommand', arguments=[Command('familydefault'), Command('sfdefault')]))
    doc.preamble.append(Command('fontsize', arguments=['10', '12']))
    doc.preamble.append(Command('selectfont'))
    doc.preamble.append(Command('renewcommand', arguments=[Command('arraystretch'), '1.5']))
    
    # Create table with ULTRA WIDE column widths
    # Page width: 21.59cm, margins: 0.6cm total, available: 20.99cm
    # Column widths: 10cm + 2cm + 2cm + 6.99cm = 20.99cm (ULTRA WIDE)
    table = Tabular('|>{\\raggedright\\arraybackslash}p{10cm}|>{\\centering\\arraybackslash}p{2cm}|>{\\centering\\arraybackslash}p{2cm}|>{\\raggedright\\arraybackslash}p{6.99cm}|')
    table.add_hline()
    
    # Header
    header_row = [bold('Model ID'), bold('Index'), bold('Type'), bold('Description')]
    table.add_row(header_row)
    table.add_hline()
    
    # Data rows with ULTRA WIDE columns
    for _, row in df.iterrows():
        data_row = []
        for col in df.columns:
            value = row[col]
            if pd.isna(value):
                wrapped_text = ""
            else:
                text = str(value)
                # Simple text wrapping for ULTRA WIDE columns
                wrapped_text = wrap_text_ultra_wide(text, 12)  # Very short lines
            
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
    output_path = output_dir / "model_library_table_ultra_wide"
    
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

def wrap_text_ultra_wide(text: str, max_chars: int) -> str:
    """Text wrapping for ULTRA WIDE columns"""
    if len(text) <= max_chars:
        return escape_latex(text)
    
    # Break at underscores first
    if '_' in text:
        parts = text.split('_')
        if len(parts) >= 2:
            # Try to break at a good point
            for i in range(1, len(parts)):
                first_half = '_'.join(parts[:i])
                second_half = '_'.join(parts[i:])
                if len(first_half) <= max_chars and len(second_half) <= max_chars:
                    return f"\\makecell[l]{{{escape_latex(first_half)} \\\\ {escape_latex(second_half)}}}"
    
    # Word breaking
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
    result = create_model_library_table_ultra_wide(df)
    print(f"✅ Ultra wide table created: {result}")
