#!/usr/bin/env python3
"""
Intelligent Sized PyLaTeX Table Generator
Optimized for 8.5" x 11" pages with Arial font and intelligent sizing.

Features:
- 8.5" x 11" page optimization
- Arial font for professional appearance
- Intelligent column width calculation
- Maximum readability and space utilization
- Holistic sizing approach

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

class IntelligentSizedPyLaTeXGenerator:
    """
    Intelligent sized PyLaTeX table generator optimized for 8.5" x 11" pages
    """
    
    def __init__(self):
        # Page dimensions (8.5" x 11" in cm)
        self.page_width = 21.59  # 8.5 inches in cm
        self.page_height = 27.94  # 11 inches in cm
        
        # Margins for professional documents
        self.left_margin = 2.5  # cm
        self.right_margin = 2.5  # cm
        self.top_margin = 2.5  # cm
        self.bottom_margin = 2.5  # cm
        
        # Available table width
        self.available_width = self.page_width - self.left_margin - self.right_margin
        
        # Font and spacing settings
        self.base_font_size = 10  # pt
        self.line_height = 1.2  # multiplier
        self.column_padding = 0.3  # cm
        
        # Text wrapping settings
        self.max_text_width = 30  # characters per line for optimal readability
        self.min_column_width = 1.2  # cm - minimum for readability
        self.max_column_width = 7.0  # cm - maximum for 8.5" page
        
    def escape_latex_text(self, text: str) -> str:
        """Escape LaTeX special characters properly"""
        if pd.isna(text) or text is None:
            return ""
        
        text = str(text)
        return escape_latex(text)
    
    def intelligent_text_wrap(self, text: str, max_chars: int = None) -> str:
        """
        Intelligent text wrapping optimized for 8.5" x 11" layout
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
        
        # Strategy 2: Break at underscores for technical content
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
    
    def analyze_content_intelligence(self, df: pd.DataFrame) -> Dict[str, Dict]:
        """
        Intelligent content analysis for optimal sizing
        """
        column_analysis = {}
        
        for col in df.columns:
            col_data = df[col].dropna()
            
            # Basic statistics
            max_length = col_data.astype(str).str.len().max() if len(col_data) > 0 else 0
            avg_length = col_data.astype(str).str.len().mean() if len(col_data) > 0 else 0
            unique_count = col_data.nunique()
            
            # Determine column type and priority
            col_lower = col.lower()
            if 'id' in col_lower or 'model' in col_lower:
                col_type = 'identifier'
                priority = 'high'
                content_density = 'high'
            elif 'description' in col_lower or 'desc' in col_lower:
                col_type = 'description'
                priority = 'high'
                content_density = 'high'
            elif 'index' in col_lower or 'type' in col_lower or 'code' in col_lower:
                col_type = 'short'
                priority = 'low'
                content_density = 'low'
            elif unique_count <= 5 and max_length <= 10:
                col_type = 'categorical'
                priority = 'low'
                content_density = 'low'
            else:
                col_type = 'general'
                priority = 'medium'
                content_density = 'medium'
            
            column_analysis[col] = {
                'type': col_type,
                'priority': priority,
                'content_density': content_density,
                'max_length': max_length,
                'avg_length': avg_length,
                'unique_count': unique_count,
                'needs_wrapping': max_length > self.max_text_width
            }
        
        return column_analysis
    
    def calculate_intelligent_column_widths(self, df: pd.DataFrame) -> List[str]:
        """
        Calculate intelligent column widths optimized for 8.5" x 11" pages
        """
        analysis = self.analyze_content_intelligence(df)
        num_cols = len(df.columns)
        
        if num_cols == 0:
            return []
        
        # Calculate base widths based on content analysis
        column_widths = []
        total_content_weight = 0
        
        for col in df.columns:
            col_info = analysis[col]
            max_length = col_info['max_length']
            
            # Calculate content weight based on type and density
            if col_info['type'] == 'identifier':
                # Identifiers need substantial space but not excessive
                base_width = min(self.max_column_width, max(4.0, max_length * 0.1))
                weight = 1.5
            elif col_info['type'] == 'description':
                # Descriptions need good space for readability
                base_width = min(self.max_column_width, max(4.0, max_length * 0.1))
                weight = 1.4
            elif col_info['type'] == 'short':
                # Short columns need minimal space
                base_width = max(self.min_column_width, min(2.0, max_length * 0.25))
                weight = 0.5
            elif col_info['type'] == 'categorical':
                # Categorical columns need moderate space
                base_width = max(self.min_column_width, min(3.0, max_length * 0.3))
                weight = 0.8
            else:
                # General columns
                base_width = max(self.min_column_width, min(4.0, max_length * 0.15))
                weight = 1.0
            
            column_widths.append(base_width)
            total_content_weight += weight
        
        # Normalize to available width with intelligent distribution
        current_total = sum(column_widths)
        if current_total > 0:
            # Use weighted distribution for better space utilization
            target_total = self.available_width - (num_cols * self.column_padding)
            
            # Apply intelligent scaling
            if current_total > target_total:
                # Scale down proportionally
                scale_factor = target_total / current_total
                column_widths = [w * scale_factor for w in column_widths]
            else:
                # Distribute extra space intelligently
                extra_space = target_total - current_total
                for i, col in enumerate(df.columns):
                    col_info = analysis[col]
                    if col_info['priority'] == 'high':
                        # Give more space to high-priority columns
                        extra_allocation = extra_space * 0.4 / sum(1 for c in df.columns if analysis[c]['priority'] == 'high')
                        column_widths[i] += extra_allocation
                    elif col_info['priority'] == 'medium':
                        # Give moderate space to medium-priority columns
                        extra_allocation = extra_space * 0.3 / sum(1 for c in df.columns if analysis[c]['priority'] == 'medium')
                        column_widths[i] += extra_allocation
        
        # Ensure minimum and maximum constraints
        column_widths = [max(self.min_column_width, min(self.max_column_width, w)) for w in column_widths]
        
        return [f"{w:.1f}cm" for w in column_widths]
    
    def create_intelligent_table(self, df: pd.DataFrame, 
                               column_widths: Optional[List[str]] = None) -> Tabular:
        """
        Create an intelligent sized PyLaTeX table
        """
        
        if df is None or df.empty:
            raise ValueError("DataFrame is empty or None")
        
        # Calculate intelligent column widths if not provided
        if column_widths is None:
            column_widths = self.calculate_intelligent_column_widths(df)
        
        # Ensure we have the right number of column widths
        num_cols = len(df.columns)
        if len(column_widths) != num_cols:
            column_widths = self.calculate_intelligent_column_widths(df)
        
        # Create column format string with optimal spacing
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
        
        # Add data rows with intelligent formatting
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
    
    def create_intelligent_document(self, table: Tabular, 
                                  title: str = "Table Document",
                                  caption: str = "Table") -> Document:
        """
        Create an intelligent sized PyLaTeX document with Arial font
        """
        
        # Create document optimized for 8.5" x 11"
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
        
        # Set Arial font
        doc.preamble.append(Command('renewcommand', arguments=[Command('familydefault'), Command('sfdefault')]))
        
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
        Generate PDF from PyLaTeX document with intelligent sizing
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
    
    def generate_intelligent_table(self, df: pd.DataFrame, 
                                 output_path: str,
                                 column_widths: Optional[List[str]] = None,
                                 caption: str = "Table",
                                 output_formats: List[str] = ['pdf', 'png', 'tex'],
                                 title: str = "Table Document") -> Dict[str, Union[bool, str]]:
        """
        Main function to generate intelligently sized table
        """
        
        results = {}
        
        try:
            print(f"📊 Generating intelligently sized table from DataFrame shape: {df.shape}")
            print(f"📏 Page dimensions: {self.page_width:.1f}cm x {self.page_height:.1f}cm")
            print(f"📏 Available table width: {self.available_width:.1f}cm")
            
            # Create table
            table = self.create_intelligent_table(df, column_widths)
            
            # Create document
            doc = self.create_intelligent_document(table, title, caption)
            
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

def create_model_library_table_intelligent(df: pd.DataFrame) -> Optional[str]:
    """
    Create model library table using intelligent sizing
    """
    
    if df is None or df.empty:
        print("❌ No data to create table from")
        return None
    
    try:
        # Initialize generator
        generator = IntelligentSizedPyLaTeXGenerator()
        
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
        output_path = output_dir / "model_library_table_intelligent"
        
        # Generate table
        results = generator.generate_intelligent_table(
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
            print("❌ All intelligent table generation methods failed")
            return None
        
    except Exception as e:
        print(f"❌ Error creating intelligent table: {e}")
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
    result = create_model_library_table_intelligent(df)
    
    if result:
        print(f"✅ Intelligent table test successful: {result}")
    else:
        print("❌ Intelligent table test failed!")
