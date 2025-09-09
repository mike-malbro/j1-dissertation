#!/usr/bin/env python3
"""
LARGE PROPER Table Generator
Table that is ACTUALLY LARGE and has PROPER text wrapping.

Features:
- ACTUALLY LARGE table size
- PROPER text wrapping that works
- NO text overlap
- Arial font
- Actually works

Author: Michael Maloney
PhD Student - Penn State Architectural Engineering Department
"""

import pandas as pd
from pathlib import Path
from pylatex import Document, Tabular, NoEscape, Command, Package, Table
from pylatex.utils import bold, escape_latex

def create_model_library_table_large_proper(df: pd.DataFrame) -> str:
    """Create a LARGE table with PROPER text wrapping"""
    
    # Create document with MINIMAL margins for MAXIMUM table space
    doc = Document(
        document_options=['letterpaper'],
        geometry_options={'margin': '0.5cm', 'top': '1cm', 'bottom': '1cm'}
    )
    doc.packages.append(Package('makecell'))
    doc.packages.append(Package('helvet'))
    doc.packages.append(Package('geometry'))
    doc.packages.append(Package('array'))
    
    # Set Arial font with LARGE size and proper spacing
    doc.preamble.append(Command('renewcommand', arguments=[Command('familydefault'), Command('sfdefault')]))
    doc.preamble.append(Command('fontsize', arguments=['12', '14']))  # LARGER font
    doc.preamble.append(Command('selectfont'))
    doc.preamble.append(Command('renewcommand', arguments=[Command('arraystretch'), '2.0']))  # MUCH better line spacing
    
    # Create table with LARGE column widths
    # Page width: 21.59cm, margins: 1cm total, available: 20.59cm
    # Column widths: 8cm + 2.5cm + 2.5cm + 7.59cm = 20.59cm (FULL WIDTH)
    table = Tabular('|>{\\raggedright\\arraybackslash}p{8cm}|>{\\centering\\arraybackslash}p{2.5cm}|>{\\centering\\arraybackslash}p{2.5cm}|>{\\raggedright\\arraybackslash}p{7.59cm}|')
    table.add_hline()
    
    # Header
    header_row = [bold('Model ID'), bold('Index'), bold('Type'), bold('Description')]
    table.add_row(header_row)
    table.add_hline()
    
    # Data rows with PROPER text wrapping
    for _, row in df.iterrows():
        data_row = []
        for col in df.columns:
            value = row[col]
            if pd.isna(value):
                wrapped_text = ""
            else:
                text = str(value)
                # PROPER text wrapping that actually works
                wrapped_text = wrap_text_properly_large(text, 20)  # Shorter lines for better wrapping
            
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
    output_path = output_dir / "model_library_table_large_proper"
    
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

def wrap_text_properly_large(text: str, max_chars: int) -> str:
    """PROPER text wrapping that actually works"""
    if len(text) <= max_chars:
        return escape_latex(text)
    
    # Break at underscores first (most important for technical text)
    if '_' in text:
        parts = text.split('_')
        if len(parts) >= 2:
            # Try to break at a good point
            for i in range(1, len(parts)):
                first_half = '_'.join(parts[:i])
                second_half = '_'.join(parts[i:])
                if len(first_half) <= max_chars and len(second_half) <= max_chars:
                    return f"\\makecell[l]{{{escape_latex(first_half)} \\\\ {escape_latex(second_half)}}}"
    
    # If underscore breaking doesn't work, try word breaking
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
    result = create_model_library_table_large_proper(df)
    print(f"✅ Large proper table created: {result}")
