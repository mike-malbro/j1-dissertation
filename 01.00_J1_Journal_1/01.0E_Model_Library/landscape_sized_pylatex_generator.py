#!/usr/bin/env python3
"""
LANDSCAPE Sized PyLaTeX Table Generator
Table that uses LANDSCAPE orientation for maximum space and NO cutoff.

Features:
- LANDSCAPE orientation for maximum table space
- ZERO text cutoff - perfect boundaries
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

class LandscapeSizedPyLaTeXGenerator:
    """
    LANDSCAPE sized PyLaTeX table generator - uses landscape orientation for maximum space
    """
    
    def __init__(self):
        # Page dimensions (8.5" x 11" in cm) - LANDSCAPE
        self.page_width = 27.94  # 11 inches in cm (landscape)
        self.page_height = 21.59  # 8.5 inches in cm (landscape)
        
        # LANDSCAPE: Reasonable margins for landscape
        self.left_margin = 2.0  # cm
        self.right_margin = 2.0  # cm
        self.top_margin = 2.5  # cm
        self.bottom_margin = 2.5  # cm
        
        # LANDSCAPE: Maximum available table width
        self.available_width = self.page_width - self.left_margin - self.right_margin
        
        # LANDSCAPE: Good font and spacing
        self.base_font_size = 11  # pt - readable
        self.line_height = 1.3  # multiplier - good spacing
        self.column_padding = 0.2  # cm - safe padding
        
        # LANDSCAPE: Better text wrapping settings
        self.max_text_width = 25  # characters per line - better for landscape
        self.min_column_width = 2.0  # cm - reasonable
        self.max_column_width = 8.0  # cm - large for landscape
        
    def escape_latex_text(self, text: str) -> str:
        """Escape LaTeX special characters properly"""
        if pd.isna(text) or text is None:
            return ""
        
        text = str(text)
        return escape_latex(text)
    
    def intelligent_text_wrap(self, text: str, max_chars: int = None) -> str:
        """
        LANDSCAPE: Intelligent text wrapping with NO cutoff
        """
        if max_chars is None:
            max_chars = self.max_text_width
            
        if len(text) <= max_chars:
            return self.escape_latex_text(text)
        
        # LANDSCAPE: Good wrapping for landscape orientation
        # Strategy 1: Break at technical patterns
        if 'mo_' in text and 'Data Center' in text:
            parts = text.split('Data Center', 1)
            if len(parts) == 2:
                prefix = parts[0].strip()
                suffix = 'Data Center' + parts[1]
                if len(prefix) <= max_chars and len(suffix) <= max_chars:
                    return f"\\makecell[l]{{{self.escape_latex_text(prefix)} \\\\ {self.escape_latex_text(suffix)}}}"
        
        # LANDSCAPE: Good underscore breaking
        if '_' in text and len(text) > max_chars:
            parts = text.split('_')
            if len(parts) >= 2:
                # Try to break at the first good break point
                for i in range(1, len(parts)):
                    first_half = '_'.join(parts[:i])
                    second_half = '_'.join(parts[i:])
                    
                    if len(first_half) <= max_chars and len(second_half) <= max_chars:
                        return f"\\makecell[l]{{{self.escape_latex_text(first_half)} \\\\ {self.escape_latex_text(second_half)}}}"
        
        # LANDSCAPE: Word-based wrapping
        return self._word_based_wrap(text, max_chars)
    
    def _word_based_wrap(self, text: str, max_chars: int) -> str:
        """LANDSCAPE: Word-based wrapping with good spacing"""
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
    
    def calculate_landscape_column_widths(self, df: pd.DataFrame) -> List[str]:
        """
        LANDSCAPE: Calculate column widths for landscape orientation
        """
        num_cols = len(df.columns)
        
        if num_cols == 0:
            return []
        
        # LANDSCAPE: Good column widths for landscape
        column_widths = []
        
        for col in df.columns:
            col_lower = col.lower()
            
            # LANDSCAPE: Good column widths
            if 'id' in col_lower or 'model' in col_lower:
                # Model ID columns - good size for landscape
                width = 7.0  # cm - good for landscape
            elif 'description' in col_lower or 'desc' in col_lower:
                # Description columns - good size for landscape
                width = 6.0  # cm - good for landscape
            elif 'index' in col_lower or 'type' in col_lower or 'code' in col_lower:
                # Short columns - reasonable size
                width = 2.0  # cm - reasonable
            else:
                # General columns - good size
                width = 5.0  # cm - good for landscape
            
            column_widths.append(width)
        
        # LANDSCAPE: Ensure total width fits within boundaries
        current_total = sum(column_widths)
        target_total = self.available_width - (num_cols * self.column_padding)
        
        # Scale to fit within boundaries
        if current_total > 0:
            scale_factor = min(1.0, target_total / current_total)
            column_widths = [w * scale_factor for w in column_widths]
        
        # Ensure minimum widths
        column_widths = [max(self.min_column_width, w) for w in column_widths]
        
        return [f"{w:.1f}cm" for w in column_widths]
    
    def create_landscape_table(self, df: pd.DataFrame, 
                          column_widths: Optional[List[str]] = None) -> Tabular:
        """
        LANDSCAPE: Create a table for landscape orientation
        """
        
        if df is None or df.empty:
            raise ValueError("DataFrame is empty or None")
        
        # Calculate LANDSCAPE column widths if not provided
        if column_widths is None:
            column_widths = self.calculate_landscape_column_widths(df)
        
        # Ensure we have the right number of column widths
        num_cols = len(df.columns)
        if len(column_widths) != num_cols:
            column_widths = self.calculate_landscape_column_widths(df)
        
        # LANDSCAPE: Create column format string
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
        
        # Add data rows with LANDSCAPE formatting
        for _, row in df.iterrows():
            data_row = []
            for col in df.columns:
                value = row[col]
                
                # Apply LANDSCAPE text wrapping
                if pd.isna(value):
                    wrapped_text = ""
                else:
                    wrapped_text = self.intelligent_text_wrap(str(value))
                
                data_row.append(NoEscape(wrapped_text))
            
            table.add_row(data_row)
        
        table.add_hline()
        
        return table
    
    def create_landscape_document(self, table: Tabular, 
                            title: str = "Table Document",
                            caption: str = "Table") -> Document:
        """
        LANDSCAPE: Create document with landscape orientation
        """
        
        # LANDSCAPE: Create document with landscape orientation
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
        doc.packages.append(Package('pdflscape'))  # Landscape orientation
        
        # LANDSCAPE: Set Arial font with good size
        doc.preamble.append(Command('renewcommand', arguments=[Command('familydefault'), Command('sfdefault')]))
        doc.preamble.append(Command('fontsize', arguments=[str(self.base_font_size), str(self.base_font_size * self.line_height)]))
        doc.preamble.append(Command('selectfont'))
        
        # Add title
        doc.preamble.append(Command('title', title))
        doc.preamble.append(Command('author', 'Generated Table'))
        doc.preamble.append(Command('date', Command('today')))
        doc.preamble.append(Command('maketitle'))
        
        # Add landscape environment with table
        doc.append(Command('begin', 'landscape'))
        doc.append(Command('begin', 'table', options='h!'))
        doc.append(Command('centering'))
        doc.append(table)
        doc.append(Command('caption', caption))
        doc.append(Command('label', 'tab:table'))
        doc.append(Command('end', 'table'))
        doc.append(Command('end', 'landscape'))
        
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
    
    def generate_landscape_table(self, df: pd.DataFrame, 
                           output_path: str,
                           column_widths: Optional[List[str]] = None,
                           caption: str = "Table",
                           output_formats: List[str] = ['pdf', 'png', 'tex'],
                           title: str = "Table Document") -> Dict[str, Union[bool, str]]:
        """
        Main function to generate LANDSCAPE sized table
        """
        
        results = {}
        
        try:
            print(f"📊 Generating LANDSCAPE sized table from DataFrame shape: {df.shape}")
            print(f"📏 Page dimensions: {self.page_width:.1f}cm x {self.page_height:.1f}cm (LANDSCAPE)")
            print(f"📏 Available table width: {self.available_width:.1f}cm")
            print(f"📏 Margins: {self.left_margin}cm (L/R), {self.top_margin}cm (T/B)")
            
            # Create table
            table = self.create_landscape_table(df, column_widths)
            
            # Create document
            doc = self.create_landscape_document(table, title, caption)
            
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

def create_model_library_table_landscape(df: pd.DataFrame) -> Optional[str]:
    """
    Create model library table using LANDSCAPE sizing
    """
    
    if df is None or df.empty:
        print("❌ No data to create table from")
        return None
    
    try:
        # Initialize generator
        generator = LandscapeSizedPyLaTeXGenerator()
        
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
        output_path = output_dir / "model_library_table_landscape"
        
        # Generate table
        results = generator.generate_landscape_table(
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
            print("❌ All LANDSCAPE table generation methods failed")
            return None
        
    except Exception as e:
        print(f"❌ Error creating LANDSCAPE table: {e}")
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
    result = create_model_library_table_landscape(df)
    
    if result:
        print(f"✅ LANDSCAPE table test successful: {result}")
    else:
        print("❌ LANDSCAPE table test failed!")
