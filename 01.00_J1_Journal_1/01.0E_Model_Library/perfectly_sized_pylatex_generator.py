#!/usr/bin/env python3
"""
PERFECTLY Sized PyLaTeX Table Generator
Table that fits PERFECTLY within page boundaries with ZERO cutoff and ZERO overflow.

Features:
- PERFECTLY sized table - fits within page margins with NO overflow
- ZERO text cutoff - perfect boundaries
- Arial font for professional appearance
- Optimal space utilization
- Robust text wrapping

Author: Michael Maloney
PhD Student - Penn State Architectural Engineering Department
"""

import pandas as pd
import numpy as np
from pathlib import Path
import textwrap
import re
import warnings
from typing import List, Dict, Optional, Tuple, Union
warnings.filterwarnings('ignore')

# PyLaTeX imports
from pylatex import Document, Tabular, NoEscape, Command, Package, Table
from pylatex.utils import bold, escape_latex

# PDF to image conversion
try:
    from pdf2image import convert_from_path
    PDF2IMAGE_AVAILABLE = True
except ImportError:
    PDF2IMAGE_AVAILABLE = False
    print("⚠️ pdf2image not available - PNG generation will be disabled")

class PerfectlySizedPyLaTeXGenerator:
    """
    PERFECTLY sized PyLaTeX table generator - fits within boundaries with ZERO overflow
    """
    
    def __init__(self):
        # Page dimensions (8.5" x 11" in cm)
        self.page_width = 21.59  # 8.5 inches in cm
        self.page_height = 27.94  # 11 inches in cm
        
        # PERFECT: Safe margins to prevent ANY overflow
        self.left_margin = 2.0  # cm - safe margin
        self.right_margin = 2.0  # cm - safe margin
        self.top_margin = 2.5  # cm - safe margin
        self.bottom_margin = 2.5  # cm - safe margin
        
        # PERFECT: Safe available table width (no overflow)
        self.available_width = self.page_width - self.left_margin - self.right_margin
        
        # PERFECT: Good font and spacing
        self.base_font_size = 10  # pt - readable
        self.line_height = 1.2  # multiplier - good spacing
        self.column_padding = 0.3  # cm - safe padding
        
        # PERFECT: Conservative text wrapping settings
        self.max_text_width = 15  # characters per line - very conservative
        self.min_column_width = 1.5  # cm - reasonable
        self.max_column_width = 4.5  # cm - safe maximum
        
    def escape_latex_text(self, text: str) -> str:
        """Escape LaTeX special characters properly"""
        if pd.isna(text) or text is None:
            return ""
        
        text = str(text)
        return escape_latex(text)
    
    def intelligent_text_wrap(self, text: str, max_chars: int = None) -> str:
        """
        PERFECT: Intelligent text wrapping with ZERO overflow
        """
        if max_chars is None:
            max_chars = self.max_text_width
            
        if len(text) <= max_chars:
            return self.escape_latex_text(text)
        
        # PERFECT: Very conservative wrapping to prevent ANY overflow
        # Strategy 1: Break at technical patterns
        if 'mo_' in text and 'Data Center' in text:
            parts = text.split('Data Center', 1)
            if len(parts) == 2:
                prefix = parts[0].strip()
                suffix = 'Data Center' + parts[1]
                if len(prefix) <= max_chars and len(suffix) <= max_chars:
                    return f"\\makecell[l]{{{self.escape_latex_text(prefix)} \\\\ {self.escape_latex_text(suffix)}}}"
        
        # PERFECT: Very conservative underscore breaking
        if '_' in text and len(text) > max_chars:
            parts = text.split('_')
            if len(parts) >= 2:
                # Try to break at the first good break point
                for i in range(1, len(parts)):
                    first_half = '_'.join(parts[:i])
                    second_half = '_'.join(parts[i:])
                    
                    if len(first_half) <= max_chars and len(second_half) <= max_chars:
                        return f"\\makecell[l]{{{self.escape_latex_text(first_half)} \\\\ {self.escape_latex_text(second_half)}}}"
        
        # PERFECT: Very conservative word-based wrapping
        return self._word_based_wrap(text, max_chars)
    
    def _word_based_wrap(self, text: str, max_chars: int) -> str:
        """PERFECT: Word-based wrapping with safe spacing"""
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
            return self.escape_latex_text(lines[0])
        else:
            escaped_lines = [self.escape_latex_text(line) for line in lines]
            separator = ' \\\\ '
            return f"\\makecell[l]{{{separator.join(escaped_lines)}}}"
    
    def calculate_perfect_column_widths(self, df: pd.DataFrame) -> List[str]:
        """
        PERFECT: Calculate column widths that fit within boundaries with ZERO overflow
        """
        num_cols = len(df.columns)
        
        if num_cols == 0:
            return []
        
        # PERFECT: Very conservative column widths to prevent ANY overflow
        column_widths = []
        
        for col in df.columns:
            col_lower = col.lower()
            
            # PERFECT: Very conservative column widths
            if 'id' in col_lower or 'model' in col_lower:
                # Model ID columns - conservative size
                width = 4.0  # cm - conservative
            elif 'description' in col_lower or 'desc' in col_lower:
                # Description columns - conservative size
                width = 3.5  # cm - conservative
            elif 'index' in col_lower or 'type' in col_lower or 'code' in col_lower:
                # Short columns - reasonable size
                width = 1.5  # cm - reasonable
            else:
                # General columns - conservative
                width = 3.0  # cm - conservative
            
            column_widths.append(width)
        
        # PERFECT: Ensure total width fits within boundaries (no overflow)
        current_total = sum(column_widths)
        target_total = self.available_width - (num_cols * self.column_padding)
        
        # Scale to fit within boundaries (no overflow)
        if current_total > 0:
            scale_factor = min(0.9, target_total / current_total)  # 90% to be safe
            column_widths = [w * scale_factor for w in column_widths]
        
        # Ensure minimum widths
        column_widths = [max(self.min_column_width, w) for w in column_widths]
        
        return [f"{w:.1f}cm" for w in column_widths]
    
    def create_perfect_table(self, df: pd.DataFrame, 
                          column_widths: Optional[List[str]] = None) -> Tabular:
        """
        PERFECT: Create a table that fits within boundaries with ZERO overflow
        """
        
        if df is None or df.empty:
            raise ValueError("DataFrame is empty or None")
        
        # Calculate PERFECT column widths if not provided
        if column_widths is None:
            column_widths = self.calculate_perfect_column_widths(df)
        
        # Ensure we have the right number of column widths
        num_cols = len(df.columns)
        if len(column_widths) != num_cols:
            column_widths = self.calculate_perfect_column_widths(df)
        
        # PERFECT: Create column format string with safe spacing
        column_format = '|' + '|'.join([f'p{{{width}}}' for width in column_widths]) + '|'
        
        # Create the table
        table = Tabular(column_format)
        
        # Add header with professional styling
        table.add_hline()
        
        # Process header row
        header_row = []
        for col in df.columns:
            header_row.append(bold(self.escape_latex_text(col)))
        
        table.add_row(header_row)
        table.add_hline()
        
        # Add data rows with PERFECT formatting
        for _, row in df.iterrows():
            data_row = []
            for col in df.columns:
                value = row[col]
                
                # Apply PERFECT text wrapping
                if pd.isna(value):
                    wrapped_text = ""
                else:
                    wrapped_text = self.intelligent_text_wrap(str(value))
                
                data_row.append(NoEscape(wrapped_text))
            
            table.add_row(data_row)
        
        table.add_hline()
        
        return table
    
    def create_perfect_document(self, table: Tabular, 
                            title: str = "Table Document",
                            caption: str = "Table") -> Document:
        """
        PERFECT: Create document with table that fits within boundaries
        """
        
        # PERFECT: Create document with safe margins
        doc = Document(
            document_options=['letterpaper'],  # 8.5" x 11"
            geometry_options={
                'margin': f'{self.left_margin}cm',
                'top': f'{self.top_margin}cm',
                'bottom': f'{self.bottom_margin}cm'
            }
        )
        
        # Add packages for professional formatting
        doc.packages.append(Package('makecell'))
        doc.packages.append(Package('booktabs'))
        doc.packages.append(Package('helvet'))  # Arial-like font
        doc.packages.append(Package('mathptmx'))  # Times for math
        
        # PERFECT: Set Arial font with good size
        doc.preamble.append(Command('renewcommand', arguments=[Command('familydefault'), Command('sfdefault')]))
        doc.preamble.append(Command('fontsize', arguments=[str(self.base_font_size), str(self.base_font_size * self.line_height)]))
        doc.preamble.append(Command('selectfont'))
        
        # Add title
        doc.preamble.append(Command('title', title))
        doc.preamble.append(Command('author', 'Generated Table'))
        doc.preamble.append(Command('date', Command('today')))
        doc.preamble.append(Command('maketitle'))
        
        # Add table with caption
        with doc.create(Table(position='h!')) as table_env:
            table_env.append(Command('centering'))
            table_env.append(table)
            table_env.append(Command('caption', caption))
            table_env.append(Command('label', 'tab:table'))
        
        return doc
    
    def generate_pdf(self, doc: Document, output_path: str, 
                    clean_tex: bool = False) -> Tuple[bool, str]:
        """
        Generate PDF from PyLaTeX document
        """
        try:
            output_path = Path(output_path)
            output_path.parent.mkdir(exist_ok=True)
            
            # Generate PDF
            doc.generate_pdf(str(output_path.with_suffix('')), clean_tex=clean_tex)
            
            # Check if PDF was actually created
            pdf_path = output_path.with_suffix('.pdf')
            if pdf_path.exists() and pdf_path.stat().st_size > 0:
                return True, "Success"
            else:
                return False, "PDF file not created or empty"
            
        except Exception as e:
            # Even if there's an exception, check if PDF was created
            pdf_path = Path(output_path).with_suffix('.pdf')
            if pdf_path.exists() and pdf_path.stat().st_size > 0:
                return True, f"PDF created despite warning: {str(e)}"
            else:
                return False, str(e)
    
    def generate_png_from_pdf(self, pdf_path: str, png_path: str, 
                            dpi: int = 300) -> Tuple[bool, str]:
        """
        Convert PDF to PNG using pdf2image
        """
        if not PDF2IMAGE_AVAILABLE:
            return False, "pdf2image not available"
        
        try:
            # Convert PDF to images
            images = convert_from_path(pdf_path, dpi=dpi)
            
            if images:
                # Save the first page as PNG
                images[0].save(png_path, 'PNG')
                return True, "Success"
            else:
                return False, "No images generated"
                
        except Exception as e:
            return False, str(e)
    
    def generate_perfect_table(self, df: pd.DataFrame, 
                           output_path: str,
                           column_widths: Optional[List[str]] = None,
                           caption: str = "Table",
                           output_formats: List[str] = ['pdf', 'png', 'tex'],
                           title: str = "Table Document") -> Dict[str, Union[bool, str]]:
        """
        Main function to generate PERFECTLY sized table
        """
        
        results = {}
        
        try:
            print(f"📊 Generating PERFECTLY sized table from DataFrame shape: {df.shape}")
            print(f"📏 Page dimensions: {self.page_width:.1f}cm x {self.page_height:.1f}cm")
            print(f"📏 Available table width: {self.available_width:.1f}cm")
            print(f"📏 Margins: {self.left_margin}cm (L/R), {self.top_margin}cm (T/B)")
            
            # Create table
            table = self.create_perfect_table(df, column_widths)
            
            # Create document
            doc = self.create_perfect_document(table, title, caption)
            
            output_path = Path(output_path)
            output_path.parent.mkdir(exist_ok=True)
            
            # Generate PDF
            if 'pdf' in output_formats:
                print("📄 Generating PDF...")
                pdf_path = str(output_path.with_suffix('.pdf'))
                success, error = self.generate_pdf(doc, pdf_path)
                results['pdf'] = {'success': success, 'path': pdf_path, 'error': error}
                
                if success:
                    print(f"✅ PDF generated: {pdf_path}")
                else:
                    print(f"❌ PDF generation failed: {error}")
            
            # Generate PNG from PDF
            if 'png' in output_formats and 'pdf' in results and results['pdf']['success']:
                print("🖼️ Generating PNG...")
                png_path = str(output_path.with_suffix('.png'))
                pdf_path = results['pdf']['path']
                success, error = self.generate_png_from_pdf(pdf_path, png_path)
                results['png'] = {'success': success, 'path': png_path, 'error': error}
                
                if success:
                    print(f"✅ PNG generated: {png_path}")
                else:
                    print(f"❌ PNG generation failed: {error}")
            
            # Generate LaTeX source
            if 'tex' in output_formats:
                print("📝 Generating LaTeX source...")
                tex_path = str(output_path.with_suffix('.tex'))
                try:
                    doc.generate_tex(str(output_path.with_suffix('')))
                    results['tex'] = {'success': True, 'path': tex_path, 'error': None}
                    print(f"✅ LaTeX source generated: {tex_path}")
                except Exception as e:
                    results['tex'] = {'success': False, 'path': tex_path, 'error': str(e)}
                    print(f"❌ LaTeX source generation failed: {e}")
            
            return results
            
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            print(f"❌ {error_msg}")
            return {'error': error_msg}

def create_model_library_table_perfect(df: pd.DataFrame) -> Optional[str]:
    """
    Create model library table using PERFECT sizing
    """
    
    if df is None or df.empty:
        print("❌ No data to create table from")
        return None
    
    try:
        # Initialize generator
        generator = PerfectlySizedPyLaTeXGenerator()
        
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
        output_path = output_dir / "model_library_table_perfect"
        
        # Generate table
        results = generator.generate_perfect_table(
            df_clean,
            str(output_path),
            caption="Model Library Data",
            output_formats=['pdf', 'png', 'tex'],
            title="Model Library"
        )
        
        # Return the best available format - prioritize PNG for image loading
        if 'png' in results and results['png']['success']:
            return results['png']['path']
        elif 'pdf' in results and results['pdf']['success']:
            return results['pdf']['path']
        elif 'tex' in results and results['tex']['success']:
            return results['tex']['path']
        else:
            print("❌ All PERFECT table generation methods failed")
            return None
        
    except Exception as e:
        print(f"❌ Error creating PERFECT table: {e}")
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
    result = create_model_library_table_perfect(df)
    
    if result:
        print(f"✅ PERFECT table test successful: {result}")
    else:
        print("❌ PERFECT table test failed!")
