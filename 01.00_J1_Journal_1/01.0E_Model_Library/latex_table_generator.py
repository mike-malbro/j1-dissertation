#!/usr/bin/env python3
"""
Robust LaTeX Table Generator for Academic Papers
Professional table generation with proper text wrapping, error handling, and PDF compilation.
"""

import pandas as pd
import subprocess
import os
import re
import tempfile
from pathlib import Path
from jinja2 import Template
import warnings
warnings.filterwarnings('ignore')

def escape_latex(text):
    """Escape LaTeX special characters in text"""
    if pd.isna(text) or text is None:
        return ""
    
    text = str(text)
    # Escape LaTeX special characters
    replacements = {
        '&': r'\&',
        '%': r'\%',
        '$': r'\$',
        '#': r'\#',
        '^': r'\textasciicircum{}',
        '_': r'\_',
        '{': r'\{',
        '}': r'\}',
        '~': r'\textasciitilde{}',
        '\\': r'\textbackslash{}'
    }
    
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    
    return text

def wrap_long_text(text, max_length=50):
    """Wrap long text using LaTeX makecell for multi-line content"""
    if len(str(text)) <= max_length:
        return escape_latex(text)
    
    # Split text into chunks
    words = str(text).split()
    lines = []
    current_line = []
    current_length = 0
    
    for word in words:
        if current_length + len(word) + 1 <= max_length:
            current_line.append(word)
            current_length += len(word) + 1
        else:
            if current_line:
                lines.append(' '.join(current_line))
            current_line = [word]
            current_length = len(word)
    
    if current_line:
        lines.append(' '.join(current_line))
    
    # Create LaTeX makecell
    escaped_lines = [escape_latex(line) for line in lines]
    return r'\makecell[l]{' + ' \\\\ '.join(escaped_lines) + '}'

def generate_latex_table(df, column_widths=None, caption="Table", label="tab:1", 
                        longtable=True, booktabs=True):
    """
    Generate a robust LaTeX table from DataFrame
    
    Args:
        df: Pandas DataFrame
        column_widths: List of column widths (e.g., ['4cm', '6cm'])
        caption: Table caption
        label: Table label for referencing
        longtable: Use longtable package for multi-page tables
        booktabs: Use booktabs for professional styling
    
    Returns:
        tuple: (latex_string, success_flag)
    """
    
    if df is None or df.empty:
        return "\\begin{table}[h]\n\\centering\n\\caption{No data available}\n\\end{table}", False
    
    # Handle large tables by chunking
    if len(df) > 100:
        print(f"⚠️ Large table detected ({len(df)} rows), chunking into smaller tables")
        # For now, just truncate to first 100 rows
        df = df.head(100)
        caption += " (First 100 rows shown)"
    
    # Process DataFrame for LaTeX
    df_processed = df.copy()
    
    # Apply text wrapping to all string columns
    for col in df_processed.columns:
        if df_processed[col].dtype == 'object':  # String columns
            df_processed[col] = df_processed[col].apply(lambda x: wrap_long_text(x, max_length=50))
        else:
            # Numeric columns - convert to string and escape
            df_processed[col] = df_processed[col].apply(lambda x: escape_latex(str(x)))
    
    # Set up column format
    num_cols = len(df_processed.columns)
    if column_widths is None:
        # Default width calculation
        default_width = max(3.0, 20.0 / num_cols)  # Distribute 20cm across columns
        column_widths = [f"{default_width:.1f}cm"] * num_cols
    
    # Ensure we have the right number of column widths
    if len(column_widths) != num_cols:
        print(f"⚠️ Column widths mismatch, using defaults")
        default_width = max(3.0, 20.0 / num_cols)
        column_widths = [f"{default_width:.1f}cm"] * num_cols
    
    # Create column format string
    column_format = '|' + '|'.join([f'p{{{width}}}' for width in column_widths]) + '|'
    
    # Generate LaTeX table
    try:
        latex_table = df_processed.to_latex(
            index=False,
            escape=False,  # We handle escaping manually
            longtable=longtable,
            column_format=column_format,
            caption=caption,
            label=label
        )
        
        return latex_table, True
        
    except Exception as e:
        print(f"❌ Error generating LaTeX table: {e}")
        # Fallback: simple table
        fallback_table = "\\begin{table}[h]\n\\centering\n\\caption{Table generation failed}\n\\end{table}"
        return fallback_table, False

def create_latex_document(table_content, title="Table Document"):
    """Create a complete LaTeX document with the table"""
    
    template_str = r"""
\documentclass{article}
\usepackage[utf8]{inputenc}
\usepackage{longtable}
\usepackage{booktabs}
\usepackage{makecell}
\usepackage{multirow}
\usepackage{array}
\usepackage{geometry}
\geometry{a4paper, margin=2cm}

\begin{document}

\title{""" + title + r"""}
\author{Generated Table}
\date{\today}
\maketitle

""" + table_content + r"""

\end{document}
"""
    
    return template_str

def compile_latex_to_pdf(latex_content, output_path, max_retries=3):
    """
    Compile LaTeX to PDF with error handling and auto-retry
    
    Args:
        latex_content: LaTeX document string
        output_path: Path for output PDF
        max_retries: Maximum number of retry attempts
    
    Returns:
        tuple: (success_flag, error_message)
    """
    
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        tex_file = temp_path / "table.tex"
        
        # Write LaTeX file
        with open(tex_file, 'w', encoding='utf-8') as f:
            f.write(latex_content)
        
        # Compile LaTeX
        for attempt in range(max_retries):
            try:
                # Run pdflatex
                result = subprocess.run([
                    'pdflatex', 
                    '-interaction=nonstopmode',
                    '-output-directory', str(temp_path),
                    str(tex_file)
                ], capture_output=True, text=True, timeout=60)
                
                # Check for overfull hbox errors
                if 'Overfull \\hbox' in result.stdout:
                    print(f"⚠️ Overfull hbox detected in attempt {attempt + 1}")
                    if attempt < max_retries - 1:
                        # Increase column widths by 20%
                        latex_content = re.sub(
                            r'p\{([0-9.]+)cm\}',
                            lambda m: f'p{{{float(m.group(1)) * 1.2:.1f}cm}}',
                            latex_content
                        )
                        with open(tex_file, 'w', encoding='utf-8') as f:
                            f.write(latex_content)
                        continue
                
                # Check if PDF was created
                pdf_file = temp_path / "table.pdf"
                if pdf_file.exists():
                    # Copy to final location
                    import shutil
                    shutil.copy2(pdf_file, output_path)
                    return True, "Success"
                else:
                    return False, f"PDF not created: {result.stderr}"
                    
            except subprocess.TimeoutExpired:
                return False, "LaTeX compilation timeout"
            except Exception as e:
                return False, f"Compilation error: {str(e)}"
        
        return False, f"Failed after {max_retries} attempts"

def generate_robust_table_pdf(df, output_path, column_widths=None, 
                            caption="Model Library Table", label="tab:model_lib"):
    """
    Main function to generate a robust LaTeX table and compile to PDF
    
    Args:
        df: Pandas DataFrame
        output_path: Output PDF path
        column_widths: List of column widths
        caption: Table caption
        label: Table label
    
    Returns:
        tuple: (success_flag, latex_string, error_message)
    """
    
    try:
        print(f"📊 Generating robust LaTeX table from DataFrame shape: {df.shape}")
        
        # Generate LaTeX table
        latex_table, table_success = generate_latex_table(
            df, column_widths, caption, label
        )
        
        if not table_success:
            return False, latex_table, "Table generation failed"
        
        # Create complete LaTeX document
        latex_document = create_latex_document(latex_table, "Model Library")
        
        # Compile to PDF
        success, error_msg = compile_latex_to_pdf(latex_document, output_path)
        
        if success:
            print(f"✅ Robust LaTeX table PDF generated: {output_path}")
            return True, latex_document, "Success"
        else:
            print(f"❌ LaTeX compilation failed: {error_msg}")
            return False, latex_document, error_msg
            
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        print(f"❌ {error_msg}")
        return False, "", error_msg

# Example usage
if __name__ == "__main__":
    # Test with sample data
    test_data = {
        'Model ID': [
            'mo_01_Data Center_DX cooled_without_ASE_1N_homogenous',
            'mo_02_Data Center_DX cooled_without_ASE_2N_heterogenous',
            'mo_03_Data Center_DX cooled_without_ASE_5N_heterogenous'
        ],
        'Index': ['01', '02', '03'],
        'Type': ['mo', 'mo', 'mo'],
        'Description': [
            'Data Center_DX cooled_without_ASE_1N_homogenous',
            'Data Center_DX cooled_without_ASE_2N_heterogenous', 
            'Data Center_DX cooled_without_ASE_5N_heterogenous'
        ]
    }
    
    df = pd.DataFrame(test_data)
    
    # Generate table with custom column widths
    column_widths = ['6cm', '2cm', '2cm', '6cm']  # Model ID, Index, Type, Description
    
    success, latex, error = generate_robust_table_pdf(
        df, 
        "test_table.pdf",
        column_widths=column_widths,
        caption="Test Model Library Table",
        label="tab:test"
    )
    
    if success:
        print("✅ Test successful!")
    else:
        print(f"❌ Test failed: {error}")
