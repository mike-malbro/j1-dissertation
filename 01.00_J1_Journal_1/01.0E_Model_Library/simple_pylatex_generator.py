#!/usr/bin/env python3
"""
Simple PyLaTeX Table Generator
Clean, robust table generation using PyLaTeX with minimal complexity.

Features:
- Simple, reliable LaTeX generation
- Intelligent text wrapping
- Multiple output formats
- Clean, readable tables
- Minimal whitespace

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

class SimplePyLaTeXGenerator:
    """
    Simple, robust PyLaTeX table generator
    """
    
    def __init__(self):
        self.max_text_width = 35  # Characters per line for wrapping
        self.min_column_width = 1.5  # Minimum column width in cm
        self.max_column_width = 8.0  # Maximum column width in cm
        
    def escape_latex_text(self, text: str) -> str:
        """Escape LaTeX special characters properly"""
        if pd.isna(text) or text is None:
            return ""
        
        text = str(text)
        return escape_latex(text)
    
    def intelligent_text_wrap(self, text: str, max_chars: int = None) -> str:
        """
        Intelligent text wrapping with multiple strategies
        """
        if max_chars is None:
            max_chars = self.max_text_width
            
        if len(text) <= max_chars:
            return self.escape_latex_text(text)
        
        # Strategy 1: Break at technical patterns
        if 'mo_' in text and 'Data Center' in text:
            parts = text.split('Data Center', 1)
            if len(parts) == 2:
                prefix = parts[0].strip()
                suffix = 'Data Center' + parts[1]
                if len(prefix) <= max_chars and len(suffix) <= max_chars:
                    return f"\\makecell[l]{{{self.escape_latex_text(prefix)} \\\\ {self.escape_latex_text(suffix)}}}"
        
        # Strategy 2: Break at underscores
        if '_' in text and len(text) > max_chars:
            parts = text.split('_')
            if len(parts) >= 3:
                # Try to break after the first two parts (mo_XX_)
                for i in range(2, len(parts)):
                    first_half = '_'.join(parts[:i])
                    second_half = '_'.join(parts[i:])
                    
                    if len(first_half) <= max_chars and len(second_half) <= max_chars:
                        return f"\\makecell[l]{{{self.escape_latex_text(first_half)} \\\\ {self.escape_latex_text(second_half)}}}"
        
        # Strategy 3: Word-based wrapping
        return self._word_based_wrap(text, max_chars)
    
    def _word_based_wrap(self, text: str, max_chars: int) -> str:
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
            return self.escape_latex_text(lines[0])
        else:
            escaped_lines = [self.escape_latex_text(line) for line in lines]
            separator = ' \\\\ '
            return f"\\makecell[l]{{{separator.join(escaped_lines)}}}"
    
    def calculate_column_widths(self, df: pd.DataFrame, total_width: float = 16.0) -> List[str]:
        """
        Calculate optimal column widths based on content analysis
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
        
        # Calculate base widths based on column type
        column_widths = []
        for i, col in enumerate(df.columns):
            col_lower = col.lower()
            max_length = col_lengths[i]
            
            if 'id' in col_lower or 'model' in col_lower:
                # Model ID columns need more space
                width = min(self.max_column_width, max(5.0, max_length * 0.12))
            elif 'description' in col_lower or 'desc' in col_lower:
                # Description columns need more space
                width = min(self.max_column_width, max(5.0, max_length * 0.12))
            elif 'index' in col_lower or 'type' in col_lower or 'code' in col_lower:
                # Short columns need minimal space
                width = max(self.min_column_width, min(2.5, max_length * 0.3))
            else:
                # General columns
                width = max(self.min_column_width, min(5.0, max_length * 0.2))
            
            column_widths.append(width)
        
        # Normalize to total width
        current_total = sum(column_widths)
        if current_total > 0:
            scale_factor = min(1.0, total_width / current_total)
            column_widths = [w * scale_factor for w in column_widths]
        
        # Ensure minimum widths
        column_widths = [max(self.min_column_width, w) for w in column_widths]
        
        return [f"{w:.1f}cm" for w in column_widths]
    
    def create_simple_table(self, df: pd.DataFrame, 
                          column_widths: Optional[List[str]] = None) -> Tabular:
        """
        Create a simple PyLaTeX table with intelligent formatting
        """
        
        if df is None or df.empty:
            raise ValueError("DataFrame is empty or None")
        
        # Calculate column widths if not provided
        if column_widths is None:
            column_widths = self.calculate_column_widths(df)
        
        # Ensure we have the right number of column widths
        num_cols = len(df.columns)
        if len(column_widths) != num_cols:
            column_widths = self.calculate_column_widths(df)
        
        # Create column format string
        column_format = '|' + '|'.join([f'p{{{width}}}' for width in column_widths]) + '|'
        
        # Create the table
        table = Tabular(column_format)
        
        # Add header
        table.add_hline()
        
        # Process header row
        header_row = []
        for col in df.columns:
            header_row.append(bold(self.escape_latex_text(col)))
        
        table.add_row(header_row)
        table.add_hline()
        
        # Add data rows
        for _, row in df.iterrows():
            data_row = []
            for col in df.columns:
                value = row[col]
                
                # Apply intelligent text wrapping
                if pd.isna(value):
                    wrapped_text = ""
                else:
                    wrapped_text = self.intelligent_text_wrap(str(value))
                
                data_row.append(NoEscape(wrapped_text))
            
            table.add_row(data_row)
        
        table.add_hline()
        
        return table
    
    def create_simple_document(self, table: Tabular, 
                             title: str = "Table Document",
                             caption: str = "Table") -> Document:
        """
        Create a simple PyLaTeX document with the table
        """
        
        # Create document with minimal setup
        doc = Document(document_options=['a4paper'], geometry_options={'margin': '2cm'})
        
        # Add only essential packages
        doc.packages.append(Package('makecell'))
        doc.packages.append(Package('booktabs'))
        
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
        Generate PDF from PyLaTeX document - FIXED to handle warnings
        """
        try:
            output_path = Path(output_path)
            output_path.parent.mkdir(exist_ok=True)
            
            # Generate PDF
            doc.generate_pdf(str(output_path.with_suffix('')), clean_tex=clean_tex)
            
            # Check if PDF was actually created (even if there were warnings)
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
    
    def generate_robust_table(self, df: pd.DataFrame, 
                            output_path: str,
                            column_widths: Optional[List[str]] = None,
                            caption: str = "Table",
                            output_formats: List[str] = ['pdf', 'png', 'tex'],
                            title: str = "Table Document") -> Dict[str, Union[bool, str]]:
        """
        Main function to generate robust table in multiple formats
        """
        
        results = {}
        
        try:
            print(f"📊 Generating simple PyLaTeX table from DataFrame shape: {df.shape}")
            
            # Create table
            table = self.create_simple_table(df, column_widths)
            
            # Create document
            doc = self.create_simple_document(table, title, caption)
            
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

def create_model_library_table_simple_pylatex(df: pd.DataFrame) -> Optional[str]:
    """
    Create model library table using simple PyLaTeX
    """
    
    if df is None or df.empty:
        print("❌ No data to create table from")
        return None
    
    try:
        # Initialize generator
        generator = SimplePyLaTeXGenerator()
        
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
        output_path = output_dir / "model_library_table_simple_pylatex"
        
        # Generate table
        results = generator.generate_robust_table(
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
            print("❌ All simple PyLaTeX table generation methods failed")
            return None
        
    except Exception as e:
        print(f"❌ Error creating simple PyLaTeX table: {e}")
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
    result = create_model_library_table_simple_pylatex(df)
    
    if result:
        print(f"✅ Simple PyLaTeX table test successful: {result}")
    else:
        print("❌ Simple PyLaTeX table test failed!")
