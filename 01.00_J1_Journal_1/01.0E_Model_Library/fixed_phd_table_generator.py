#!/usr/bin/env python3
"""
FIXED PhD-Level Robust LaTeX Table Generator
Addresses all identified problems:
1. Text truncation issues
2. Improper LaTeX escaping
3. Column width problems
4. Missing text wrapping implementation

Author: Michael Maloney
PhD Student - Penn State Architectural Engineering Department
"""

import pandas as pd
import subprocess
import os
import re
import tempfile
import textwrap
from pathlib import Path
from jinja2 import Template
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from PIL import Image, ImageDraw, ImageFont
import warnings
warnings.filterwarnings('ignore')

class FixedPhDTableGenerator:
    """
    FIXED PhD-level robust table generator addressing all identified issues
    """
    
    def __init__(self):
        self.latex_packages = [
            'longtable', 'booktabs', 'makecell', 'multirow', 
            'array', 'geometry', 'xcolor', 'colortbl', 'tabularx'
        ]
        self.max_retries = 3
        self.default_font_size = 10
        
    def escape_latex_properly(self, text):
        """FIXED: Proper LaTeX character escaping"""
        if pd.isna(text) or text is None:
            return ""
        
        text = str(text)
        # FIXED: Proper LaTeX character escaping
        replacements = {
            '&': r'\&',
            '%': r'\%',
            '$': r'\$',
            '#': r'\#',
            '^': r'\textasciicircum{}',
            '_': r'\_',  # CORRECT underscore escaping
            '{': r'\{',
            '}': r'\}',
            '~': r'\textasciitilde{}',
            '\\': r'\textbackslash{}',
            '|': r'\textbar{}',
            '<': r'\textless{}',
            '>': r'\textgreater{}'
        }
        
        for char, replacement in replacements.items():
            text = text.replace(char, replacement)
        
        return text
    
    def intelligent_text_wrap_fixed(self, text, max_chars=35):
        """
        FIXED: Intelligent text wrapping that actually works
        """
        if len(str(text)) <= max_chars:
            return self.escape_latex_properly(text)
        
        text = str(text)
        
        # Special handling for model IDs - IMPROVED
        if 'mo_' in text and 'Data Center' in text:
            # Break after model prefix and before "Data Center"
            parts = text.split('Data Center', 1)
            if len(parts) == 2:
                prefix = parts[0].strip()
                suffix = 'Data Center' + parts[1]
                if len(prefix) <= max_chars and len(suffix) <= max_chars:
                    return f"\\makecell[l]{{{self.escape_latex_properly(prefix)} \\\\ {self.escape_latex_properly(suffix)}}}"
        
        # Break at underscores for technical identifiers - IMPROVED
        if '_' in text and len(text) > max_chars:
            parts = text.split('_')
            if len(parts) >= 3:
                # Find the best break point - try after "mo_XX_" pattern
                for i in range(2, len(parts)):
                    first_half = '_'.join(parts[:i])
                    second_half = '_'.join(parts[i:])
                    
                    if len(first_half) <= max_chars and len(second_half) <= max_chars:
                        return f"\\makecell[l]{{{self.escape_latex_properly(first_half)} \\\\ {self.escape_latex_properly(second_half)}}}"
                
                # Fallback: split at middle
                mid_point = len(parts) // 2
                first_half = '_'.join(parts[:mid_point])
                second_half = '_'.join(parts[mid_point:])
                return f"\\makecell[l]{{{self.escape_latex_properly(first_half)} \\\\ {self.escape_latex_properly(second_half)}}}"
        
        # Break at hyphens - IMPROVED
        if '-' in text and len(text) > max_chars:
            parts = text.split('-')
            if len(parts) >= 2:
                # Find best break point
                for i in range(1, len(parts)):
                    first_half = '-'.join(parts[:i])
                    second_half = '-'.join(parts[i:])
                    
                    if len(first_half) <= max_chars and len(second_half) <= max_chars:
                        return f"\\makecell[l]{{{self.escape_latex_properly(first_half)} \\\\ {self.escape_latex_properly(second_half)}}}"
        
        # Fallback to word-based wrapping
        return self._word_based_wrap(text, max_chars)
    
    def _word_based_wrap(self, text, max_chars):
        """Word-based wrapping with makecell"""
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
            return self.escape_latex_properly(lines[0])
        else:
            escaped_lines = [self.escape_latex_properly(line) for line in lines]
            separator = ' \\\\ '
            return f"\\makecell[l]{{{separator.join(escaped_lines)}}}"
    
    def calculate_optimal_column_widths_fixed(self, df, max_total_width=18.0):
        """
        FIXED: Calculate optimal column widths based on content analysis
        """
        num_cols = len(df.columns)
        if num_cols == 0:
            return []
        
        # Analyze content length for each column
        col_lengths = []
        for col in df.columns:
            max_length = 0
            for value in df[col]:
                text_length = len(str(value))
                max_length = max(max_length, text_length)
            col_lengths.append(max_length)
        
        # FIXED: Special handling for known column types
        column_widths = []
        for i, col in enumerate(df.columns):
            col_lower = col.lower()
            if 'id' in col_lower or 'model' in col_lower:
                # Model ID columns need more space
                width = min(7.0, max(5.0, col_lengths[i] * 0.12))
            elif 'description' in col_lower or 'desc' in col_lower:
                # Description columns need more space
                width = min(7.0, max(5.0, col_lengths[i] * 0.12))
            elif 'index' in col_lower or 'type' in col_lower:
                # Short columns need less space
                width = max(1.5, min(2.0, col_lengths[i] * 0.25))
            else:
                # Default calculation
                width = max(2.0, min(5.0, col_lengths[i] * 0.15))
            
            column_widths.append(width)
        
        # Normalize to exact total width
        current_total = sum(column_widths)
        if current_total > 0:
            column_widths = [w * max_total_width / current_total for w in column_widths]
        
        return [f"{w:.1f}cm" for w in column_widths]
    
    def generate_latex_table_fixed(self, df, column_widths=None, caption="Table", 
                                 label="tab:1", longtable=False, booktabs=True):
        """
        FIXED: Generate robust LaTeX table with proper text wrapping
        """
        
        if df is None or df.empty:
            return "\\begin{table}[h]\n\\centering\n\\caption{No data available}\n\\end{table}", False
        
        try:
            # Process DataFrame with FIXED text wrapping
            df_processed = df.copy()
            
            # Apply FIXED intelligent text wrapping
            for col in df_processed.columns:
                if df_processed[col].dtype == 'object':
                    df_processed[col] = df_processed[col].apply(
                        lambda x: self.intelligent_text_wrap_fixed(x, max_chars=35)
                    )
                else:
                    df_processed[col] = df_processed[col].apply(
                        lambda x: self.escape_latex_properly(str(x))
                    )
            
            # Calculate optimal column widths if not provided
            if column_widths is None:
                column_widths = self.calculate_optimal_column_widths_fixed(df_processed)
            
            # Ensure correct number of column widths
            num_cols = len(df_processed.columns)
            if len(column_widths) != num_cols:
                print(f"⚠️ Adjusting column widths from {len(column_widths)} to {num_cols}")
                column_widths = self.calculate_optimal_column_widths_fixed(df_processed)
            
            # FIXED: Create proper column format string for text wrapping
            column_format = '|' + '|'.join([f'p{{{width}}}' for width in column_widths]) + '|'
            
            # Generate LaTeX table with FIXED settings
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
            return f"\\begin{{table}}[h]\n\\centering\n\\caption{{Table generation failed: {str(e)}}}\n\\end{{table}}", False
    
    def create_latex_document_fixed(self, table_content, title="Table Document"):
        """FIXED: Create complete LaTeX document with proper packages"""
        
        packages_str = '\n'.join([f'\\usepackage{{{pkg}}}' for pkg in self.latex_packages])
        
        template_str = f"""\\documentclass{{article}}
\\usepackage[utf8]{{inputenc}}
{packages_str}
\\usepackage{{geometry}}
\\geometry{{a4paper, margin=1.5cm}}

\\begin{{document}}

\\title{{{title}}}
\\author{{Generated Table}}
\\date{{\\today}}
\\maketitle

{table_content}

\\end{{document}}
"""
        return template_str
    
    def compile_latex_to_pdf_fixed(self, latex_content, output_path, max_retries=None):
        """FIXED: Compile LaTeX to PDF with comprehensive error handling"""
        
        if max_retries is None:
            max_retries = self.max_retries
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            tex_file = temp_path / "table.tex"
            
            # Write LaTeX file
            with open(tex_file, 'w', encoding='utf-8') as f:
                f.write(latex_content)
            
            # Compile LaTeX with retry logic
            for attempt in range(max_retries):
                try:
                    # Run pdflatex with comprehensive options
                    result = subprocess.run([
                        'pdflatex', 
                        '-interaction=nonstopmode',
                        '-halt-on-error',
                        '-output-directory', str(temp_path),
                        str(tex_file)
                    ], capture_output=True, text=True, timeout=120)
                    
                    # Check for common LaTeX errors
                    if 'Overfull \\hbox' in result.stdout:
                        print(f"⚠️ Overfull hbox detected in attempt {attempt + 1}")
                        if attempt < max_retries - 1:
                            # Adjust column widths
                            latex_content = self._fix_overfull_hbox_fixed(latex_content)
                            with open(tex_file, 'w', encoding='utf-8') as f:
                                f.write(latex_content)
                            continue
                    
                    if 'Undefined control sequence' in result.stdout:
                        print(f"❌ Undefined control sequence in LaTeX")
                        return False, "LaTeX compilation error: undefined control sequence"
                    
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
    
    def _fix_overfull_hbox_fixed(self, latex_content):
        """FIXED: Fix overfull hbox errors by adjusting column widths"""
        # Increase column widths by 15%
        def increase_width(match):
            width = float(match.group(1))
            return f'p{{{width * 1.15:.1f}cm}}'
        
        return re.sub(r'p\{([0-9.]+)cm\}', increase_width, latex_content)
    
    def create_matplotlib_table_fixed(self, df, output_path, title="Table", 
                                    figsize=(20, 12), font_size=14):
        """
        FIXED: Create high-quality matplotlib table as fallback
        """
        
        if df is None or df.empty:
            return False
        
        try:
            # Process data with FIXED text wrapping
            df_processed = df.copy()
            for col in df_processed.columns:
                if df_processed[col].dtype == 'object':
                    df_processed[col] = df_processed[col].apply(
                        lambda x: self._wrap_text_for_matplotlib_fixed(str(x), 40)
                    )
            
            # Create figure
            fig, ax = plt.subplots(figsize=figsize)
            ax.axis('tight')
            ax.axis('off')
            
            # Create table
            table_data = []
            for _, row in df_processed.iterrows():
                table_data.append([str(cell) for cell in row])
            
            table = ax.table(
                cellText=table_data,
                colLabels=list(df_processed.columns),
                cellLoc='left',
                loc='center',
                bbox=[0, 0, 1, 1]
            )
            
            # FIXED: Professional styling with proper sizing
            table.auto_set_font_size(False)
            table.set_fontsize(font_size)
            
            # Style header
            for i in range(len(df_processed.columns)):
                table[(0, i)].set_facecolor('#f8f9fa')
                table[(0, i)].set_text_props(weight='bold', color='black')
                table[(0, i)].set_edgecolor('black')
                table[(0, i)].set_linewidth(1.5)
                table[(0, i)].set_height(0.15)  # FIXED: Proper row height
            
            # Style data rows
            for i in range(1, len(table_data) + 1):
                for j in range(len(df_processed.columns)):
                    if i % 2 == 0:
                        table[(i, j)].set_facecolor('#ffffff')
                    else:
                        table[(i, j)].set_facecolor('#f8f9fa')
                    
                    table[(i, j)].set_text_props(color='black')
                    table[(i, j)].set_edgecolor('#dee2e6')
                    table[(i, j)].set_linewidth(1.0)
                    table[(i, j)].set_height(0.15)  # FIXED: Proper row height
            
            # Add title
            if title:
                fig.suptitle(title, fontsize=18, fontweight='bold', y=0.95)
            
            # Save
            output_path = Path(output_path)
            output_path.parent.mkdir(exist_ok=True)
            plt.savefig(output_path, dpi=300, bbox_inches='tight', 
                       facecolor='white', edgecolor='none')
            plt.close()
            
            return True
            
        except Exception as e:
            print(f"❌ Error creating matplotlib table: {e}")
            return False
    
    def _wrap_text_for_matplotlib_fixed(self, text, max_chars):
        """FIXED: Wrap text for matplotlib display"""
        if len(text) <= max_chars:
            return text
        
        # Special handling for model IDs
        if 'mo_' in text and 'Data Center' in text:
            parts = text.split('Data Center', 1)
            if len(parts) == 2:
                prefix = parts[0].strip()
                suffix = 'Data Center' + parts[1]
                if len(prefix) <= max_chars and len(suffix) <= max_chars:
                    return f"{prefix}\n{suffix}"
        
        # Break at underscores
        if '_' in text and len(text) > max_chars:
            parts = text.split('_')
            if len(parts) >= 3:
                for i in range(2, len(parts)):
                    first_half = '_'.join(parts[:i])
                    second_half = '_'.join(parts[i:])
                    
                    if len(first_half) <= max_chars and len(second_half) <= max_chars:
                        return f"{first_half}\n{second_half}"
        
        # Fallback to word-based wrapping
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
        
        return '\n'.join(lines)
    
    def generate_robust_table_fixed(self, df, output_path, column_widths=None, 
                                  caption="Model Library Table", label="tab:model_lib",
                                  output_format='all'):
        """
        FIXED: Main function to generate robust table addressing all issues
        """
        
        try:
            print(f"📊 Generating FIXED PhD-level robust table from DataFrame shape: {df.shape}")
            
            # Generate LaTeX table with FIXED implementation
            latex_table, table_success = self.generate_latex_table_fixed(
                df, column_widths, caption, label
            )
            
            if not table_success:
                return False, latex_table, "Table generation failed"
            
            success = False
            error_msg = ""
            
            if output_format in ['pdf', 'all']:
                # Create complete LaTeX document
                latex_document = self.create_latex_document_fixed(latex_table, "Model Library")
                
                # Compile to PDF
                pdf_path = Path(output_path).with_suffix('.pdf')
                success, error_msg = self.compile_latex_to_pdf_fixed(latex_document, pdf_path)
                
                if success:
                    print(f"✅ FIXED LaTeX table PDF generated: {pdf_path}")
                else:
                    print(f"❌ LaTeX compilation failed: {error_msg}")
            
            if output_format in ['png', 'all'] or not success:
                # Fallback to FIXED matplotlib
                png_path = Path(output_path).with_suffix('.png')
                success = self.create_matplotlib_table_fixed(df, png_path, caption)
                
                if success:
                    print(f"✅ FIXED matplotlib table generated: {png_path}")
                else:
                    print(f"❌ FIXED matplotlib table generation failed")
            
            if output_format == 'latex':
                # Save LaTeX source
                latex_path = Path(output_path).with_suffix('.tex')
                with open(latex_path, 'w', encoding='utf-8') as f:
                    f.write(latex_table)
                success = True
                print(f"✅ FIXED LaTeX source saved: {latex_path}")
            
            return success, latex_table, error_msg
            
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            print(f"❌ {error_msg}")
            return False, "", error_msg

def create_model_library_table_fixed(df):
    """
    FIXED: Create PhD-level model library table addressing all issues
    """
    
    if df is None or df.empty:
        print("❌ No data to create table from")
        return None
    
    try:
        # Initialize FIXED generator
        generator = FixedPhDTableGenerator()
        
        # Prepare DataFrame
        df_clean = df.copy()
        
        # Rename columns for display
        column_mapping = {
            'ID': 'Model ID',
            'Index': 'Index', 
            'Prefix': 'Type',
            'Desc': 'Description'
        }
        
        for old_name, new_name in column_mapping.items():
            if old_name in df_clean.columns:
                df_clean = df_clean.rename(columns={old_name: new_name})
        
        # Create output path
        output_dir = Path(__file__).parent / "output"
        output_dir.mkdir(exist_ok=True)
        output_path = output_dir / "model_library_table_fixed"
        
        # Generate table with FIXED implementation
        success, latex, error = generator.generate_robust_table_fixed(
            df_clean,
            str(output_path),
            caption="Model Library Data",
            label="tab:model_lib",
            output_format='all'  # Generate both PDF and PNG
        )
        
        if success:
            # Return the PNG path for integration
            png_path = output_path.with_suffix('.png')
            if png_path.exists():
                return png_path
            else:
                # Fallback to PDF
                pdf_path = output_path.with_suffix('.pdf')
                if pdf_path.exists():
                    return pdf_path
        
        print(f"❌ FIXED table generation failed: {error}")
        return None
        
    except Exception as e:
        print(f"❌ Error creating FIXED table: {e}")
        return None

# Test function
if __name__ == "__main__":
    # Test with sample data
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
    result = create_model_library_table_fixed(df)
    
    if result:
        print(f"✅ FIXED table test successful: {result}")
    else:
        print("❌ FIXED table test failed!")
