#!/usr/bin/env python3
"""
FIXED Sized PyLaTeX Table Generator
Properly sized for 8.5" x 11" pages with NO text overlap and maximum readability.

Features:
- LARGE table size for maximum readability
- NO text overlap - proper spacing
- Arial font for professional appearance
- Maximum space utilization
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

class FixedSizedPyLaTeXGenerator:
    """
    FIXED sized PyLaTeX table generator - LARGE and NO overlap
    """
    
    def __init__(self):
        # Page dimensions (8.5" x 11" in cm)
        self.page_width = 21.59  # 8.5 inches in cm
        self.page_height = 27.94  # 11 inches in cm
        
        # FIXED: Smaller margins to maximize table space
        self.left_margin = 1.5  # cm - REDUCED from 2.5cm
        self.right_margin = 1.5  # cm - REDUCED from 2.5cm
        self.top_margin = 2.0  # cm - REDUCED from 2.5cm
        self.bottom_margin = 2.0  # cm - REDUCED from 2.5cm
        
        # FIXED: Much larger available table width
        self.available_width = self.page_width - self.left_margin - self.right_margin
        
        # FIXED: Larger font and better spacing
        self.base_font_size = 11  # pt - INCREASED from 10pt
        self.line_height = 1.3  # multiplier - INCREASED from 1.2
        self.column_padding = 0.2  # cm - REDUCED for more space
        
        # FIXED: Better text wrapping settings
        self.max_text_width = 25  # characters per line - REDUCED for better wrapping
        self.min_column_width = 2.0  # cm - INCREASED from 1.2cm
        self.max_column_width = 8.0  # cm - INCREASED from 7.0cm
        
    def escape_latex_text(self, text: str) -> str:
        """Escape LaTeX special characters properly"""
        if pd.isna(text) or text is None:
            return ""
        
        text = str(text)
        return escape_latex(text)
    
    def intelligent_text_wrap(self, text: str, max_chars: int = None) -> str:
        """
        FIXED: Intelligent text wrapping with NO overlap
        """
        if max_chars is None:
            max_chars = self.max_text_width
            
        if len(text) <= max_chars:
            return self.escape_latex_text(text)
        
        # FIXED: More aggressive wrapping to prevent overlap
        # Strategy 1: Break at technical patterns
        if 'mo_' in text and 'Data Center' in text:
            parts = text.split('Data Center', 1)
            if len(parts) == 2:
                prefix = parts[0].strip()
                suffix = 'Data Center' + parts[1]
                if len(prefix) <= max_chars and len(suffix) <= max_chars:
                    return f"\\makecell[l]{{{self.escape_latex_text(prefix)} \\\\ {self.escape_latex_text(suffix)}}}"
        
        # FIXED: More aggressive underscore breaking
        if '_' in text and len(text) > max_chars:
            parts = text.split('_')
            if len(parts) >= 2:
                # Try to break at the first good break point
                for i in range(1, len(parts)):
                    first_half = '_'.join(parts[:i])
                    second_half = '_'.join(parts[i:])
                    
                    if len(first_half) <= max_chars and len(second_half) <= max_chars:
                        return f"\\makecell[l]{{{self.escape_latex_text(first_half)} \\\\ {self.escape_latex_text(second_half)}}}"
        
        # FIXED: More aggressive word-based wrapping
        return self._word_based_wrap(text, max_chars)
    
    def _word_based_wrap(self, text: str, max_chars: int) -> str:
        """FIXED: Word-based wrapping with better spacing"""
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
    
    def calculate_fixed_column_widths(self, df: pd.DataFrame) -> List[str]:
        """
        FIXED: Calculate LARGE column widths with NO overlap
        """
        num_cols = len(df.columns)
        
        if num_cols == 0:
            return []
        
        # FIXED: Much larger base widths for better readability
        column_widths = []
        
        for col in df.columns:
            col_lower = col.lower()
            
            # FIXED: Much larger column widths
            if 'id' in col_lower or 'model' in col_lower:
                # Model ID columns - LARGE for readability
                width = 7.5  # INCREASED from 6.4cm
            elif 'description' in col_lower or 'desc' in col_lower:
                # Description columns - LARGE for readability
                width = 7.0  # INCREASED from 5.8cm
            elif 'index' in col_lower or 'type' in col_lower or 'code' in col_lower:
                # Short columns - larger for readability
                width = 2.0  # INCREASED from 1.2cm
            else:
                # General columns - larger
                width = 5.0  # INCREASED from 4.0cm
            
            column_widths.append(width)
        
        # FIXED: Use maximum available width
        current_total = sum(column_widths)
        target_total = self.available_width - (num_cols * self.column_padding)
        
        # Scale to use maximum available space
        if current_total > 0:
            scale_factor = target_total / current_total
            column_widths = [w * scale_factor for w in column_widths]
        
        # Ensure minimum widths
        column_widths = [max(self.min_column_width, w) for w in column_widths]
        
        return [f"{w:.1f}cm" for w in column_widths]
    
    def create_fixed_table(self, df: pd.DataFrame, 
                          column_widths: Optional[List[str]] = None) -> Tabular:
        """
        FIXED: Create a LARGE table with NO overlap
        """
        
        if df is None or df.empty:
            raise ValueError("DataFrame is empty or None")
        
        # Calculate FIXED column widths if not provided
        if column_widths is None:
            column_widths = self.calculate_fixed_column_widths(df)
        
        # Ensure we have the right number of column widths
        num_cols = len(df.columns)
        if len(column_widths) != num_cols:
            column_widths = self.calculate_fixed_column_widths(df)
        
        # FIXED: Create column format string with better spacing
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
        
        # Add data rows with FIXED formatting
        for _, row in df.iterrows():
            data_row = []
            for col in df.columns:
                value = row[col]
                
                # Apply FIXED text wrapping
                if pd.isna(value):
                    wrapped_text = ""
                else:
                    wrapped_text = self.intelligent_text_wrap(str(value))
                
                data_row.append(NoEscape(wrapped_text))
            
            table.add_row(data_row)
        
        table.add_hline()
        
        return table
    
    def create_fixed_document(self, table: Tabular, 
                            title: str = "Table Document",
                            caption: str = "Table") -> Document:
        """
        FIXED: Create document with LARGE table and Arial font
        """
        
        # FIXED: Create document with smaller margins for larger table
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
        
        # FIXED: Set Arial font with larger size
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
    
    def generate_fixed_table(self, df: pd.DataFrame, 
                           output_path: str,
                           column_widths: Optional[List[str]] = None,
                           caption: str = "Table",
                           output_formats: List[str] = ['pdf', 'png', 'tex'],
                           title: str = "Table Document") -> Dict[str, Union[bool, str]]:
        """
        Main function to generate FIXED sized table
        """
        
        results = {}
        
        try:
            print(f"📊 Generating FIXED sized table from DataFrame shape: {df.shape}")
            print(f"📏 Page dimensions: {self.page_width:.1f}cm x {self.page_height:.1f}cm")
            print(f"📏 Available table width: {self.available_width:.1f}cm")
            print(f"📏 Margins: {self.left_margin}cm (L/R), {self.top_margin}cm (T/B)")
            
            # Create table
            table = self.create_fixed_table(df, column_widths)
            
            # Create document
            doc = self.create_fixed_document(table, title, caption)
            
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

def create_model_library_table_fixed(df: pd.DataFrame) -> Optional[str]:
    """
    Create model library table using FIXED sizing
    """
    
    if df is None or df.empty:
        print("❌ No data to create table from")
        return None
    
    try:
        # Initialize generator
        generator = FixedSizedPyLaTeXGenerator()
        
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
        
        # Generate table
        results = generator.generate_fixed_table(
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
            print("❌ All FIXED table generation methods failed")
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
