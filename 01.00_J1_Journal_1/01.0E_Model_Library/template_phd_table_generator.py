#!/usr/bin/env python3
"""
PhD-Level Table Generator Template
Complete template for importing Google Sheet data and generating publication-quality tables.

This template demonstrates:
1. Google Sheet data import with robust error handling
2. PhD-level LaTeX table generation with intelligent text wrapping
3. Multiple output formats (PDF, PNG, LaTeX source)
4. Academic formatting standards compliance
5. Fallback mechanisms for reliability

Usage:
    python3 template_phd_table_generator.py

Author: Michael Maloney
PhD Student - Penn State Architectural Engineering Department
"""

import sys
import io
import requests
import pandas as pd
from pathlib import Path
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Import the PhD-level table generator
from phd_robust_table_generator import PhDTableGenerator, create_model_library_table_phd

class GoogleSheetTableTemplate:
    """
    Complete template for Google Sheet to PhD-level table generation
    """
    
    def __init__(self):
        self.generator = PhDTableGenerator()
        self.output_dir = Path(__file__).parent / "output"
        self.output_dir.mkdir(exist_ok=True)
    
    def download_google_sheet_data(self, spreadsheet_url, sheet_name=None, timeout=30):
        """
        Download data from Google Sheet with robust error handling
        
        Args:
            spreadsheet_url: Full Google Sheets URL
            sheet_name: Specific sheet name (optional)
            timeout: Request timeout in seconds
        
        Returns:
            DataFrame or None
        """
        
        try:
            print(f"📥 Downloading data from Google Sheet...")
            print(f"🔗 URL: {spreadsheet_url}")
            
            # Extract spreadsheet ID from URL
            if '/d/' in spreadsheet_url:
                spreadsheet_id = spreadsheet_url.split('/d/')[1].split('/')[0]
            else:
                raise ValueError("Invalid Google Sheets URL format")
            
            # Construct CSV export URL
            if sheet_name:
                csv_url = f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/gviz/tq?tqx=out:csv&sheet={sheet_name}"
                print(f"📊 Reading from sheet: {sheet_name}")
            else:
                csv_url = f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/gviz/tq?tqx=out:csv"
                print(f"📊 Reading from default sheet")
            
            # Download CSV data
            response = requests.get(csv_url, timeout=timeout)
            response.raise_for_status()
            
            # Parse CSV data
            csv_data = response.text
            
            # Save raw CSV for reference
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            csv_path = self.output_dir / f"google_sheet_data_{timestamp}.csv"
            with open(csv_path, 'w', encoding='utf-8') as f:
                f.write(csv_data)
            
            print(f"✅ Downloaded CSV: {csv_path}")
            
            # Parse with pandas
            df = pd.read_csv(io.StringIO(csv_data))
            
            # Clean data
            df = df.dropna(how='all')  # Remove completely empty rows
            df = df.fillna('')  # Replace NaN with empty string
            
            print(f"✅ Data shape: {df.shape}")
            print(f"✅ Columns: {list(df.columns)}")
            print(f"✅ Data preview:")
            print(df.head())
            
            return df
            
        except requests.exceptions.Timeout:
            print(f"❌ Request timeout after {timeout} seconds")
            return None
        except requests.exceptions.RequestException as e:
            print(f"❌ Network error: {e}")
            return None
        except Exception as e:
            print(f"❌ Error downloading data: {e}")
            return None
    
    def process_data_for_table(self, df, column_mapping=None, filter_conditions=None):
        """
        Process DataFrame for table generation
        
        Args:
            df: Input DataFrame
            column_mapping: Dictionary mapping old column names to new ones
            filter_conditions: Dictionary of column:value filters
        
        Returns:
            Processed DataFrame
        """
        
        if df is None or df.empty:
            print("❌ No data to process")
            return None
        
        try:
            df_processed = df.copy()
            
            # Apply column mapping
            if column_mapping:
                print(f"🔄 Applying column mapping: {column_mapping}")
                df_processed = df_processed.rename(columns=column_mapping)
            
            # Apply filters
            if filter_conditions:
                print(f"🔍 Applying filters: {filter_conditions}")
                for column, value in filter_conditions.items():
                    if column in df_processed.columns:
                        df_processed = df_processed[df_processed[column] == value]
            
            # Clean column names
            df_processed.columns = df_processed.columns.str.strip().str.replace('\n', ' ').str.replace('\r', ' ')
            
            # Remove completely empty rows
            df_processed = df_processed.dropna(how='all')
            df_processed = df_processed.reset_index(drop=True)
            
            print(f"✅ Processed data shape: {df_processed.shape}")
            print(f"✅ Final columns: {list(df_processed.columns)}")
            
            return df_processed
            
        except Exception as e:
            print(f"❌ Error processing data: {e}")
            return None
    
    def generate_table_multiple_formats(self, df, base_name, caption="Table", 
                                      label="tab:1", column_widths=None):
        """
        Generate table in multiple formats (PDF, PNG, LaTeX)
        
        Args:
            df: DataFrame
            base_name: Base name for output files
            caption: Table caption
            label: Table label
            column_widths: Custom column widths
        
        Returns:
            Dictionary of generated file paths
        """
        
        if df is None or df.empty:
            print("❌ No data to generate table from")
            return {}
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = self.output_dir / f"{base_name}_{timestamp}"
            
            results = {}
            
            # Generate PDF
            print(f"📄 Generating PDF table...")
            success, latex, error = self.generator.generate_robust_table(
                df, str(output_path), column_widths, caption, label, 'pdf'
            )
            if success:
                pdf_path = output_path.with_suffix('.pdf')
                results['pdf'] = pdf_path
                print(f"✅ PDF generated: {pdf_path}")
            else:
                print(f"❌ PDF generation failed: {error}")
            
            # Generate PNG
            print(f"🖼️ Generating PNG table...")
            success, latex, error = self.generator.generate_robust_table(
                df, str(output_path), column_widths, caption, label, 'png'
            )
            if success:
                png_path = output_path.with_suffix('.png')
                results['png'] = png_path
                print(f"✅ PNG generated: {png_path}")
            else:
                print(f"❌ PNG generation failed: {error}")
            
            # Generate LaTeX source
            print(f"📝 Generating LaTeX source...")
            success, latex, error = self.generator.generate_robust_table(
                df, str(output_path), column_widths, caption, label, 'latex'
            )
            if success:
                tex_path = output_path.with_suffix('.tex')
                results['latex'] = tex_path
                print(f"✅ LaTeX source generated: {tex_path}")
            else:
                print(f"❌ LaTeX source generation failed: {error}")
            
            return results
            
        except Exception as e:
            print(f"❌ Error generating multiple formats: {e}")
            return {}
    
    def create_comprehensive_report(self, df, spreadsheet_url, sheet_name=None):
        """
        Create comprehensive report with table and metadata
        
        Args:
            df: DataFrame
            spreadsheet_url: Source URL
            sheet_name: Sheet name
        
        Returns:
            Report file path or None
        """
        
        if df is None or df.empty:
            return None
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_path = self.output_dir / f"table_report_{timestamp}.txt"
            
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write("PhD-Level Table Generation Report\n")
                f.write("=" * 50 + "\n\n")
                f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Source URL: {spreadsheet_url}\n")
                if sheet_name:
                    f.write(f"Sheet Name: {sheet_name}\n")
                f.write(f"Data Shape: {df.shape}\n")
                f.write(f"Columns: {list(df.columns)}\n\n")
                
                f.write("Data Summary:\n")
                f.write("-" * 20 + "\n")
                f.write(df.to_string())
                f.write("\n\n")
                
                f.write("Column Statistics:\n")
                f.write("-" * 20 + "\n")
                for col in df.columns:
                    if df[col].dtype == 'object':
                        unique_count = df[col].nunique()
                        f.write(f"{col}: {unique_count} unique values\n")
                    else:
                        f.write(f"{col}: numeric column\n")
            
            print(f"✅ Report generated: {report_path}")
            return report_path
            
        except Exception as e:
            print(f"❌ Error creating report: {e}")
            return None

def main():
    """
    Main function demonstrating the complete workflow
    """
    
    print("🎓 PhD-Level Table Generator Template")
    print("=" * 50)
    
    # Initialize template
    template = GoogleSheetTableTemplate()
    
    # Example 1: Model Library Data (from your current use case)
    print("\n📚 Example 1: Model Library Data")
    print("-" * 30)
    
    model_library_url = "https://docs.google.com/spreadsheets/d/1q_i0d0X4bdCIv_1Cr6pmbcj4iRqMcsYiPjCxK62E1cA/edit?gid=1907094472#gid=1907094472"
    
    # Download data
    df_model = template.download_google_sheet_data(model_library_url, "model_library")
    
    if df_model is not None:
        # Process data
        column_mapping = {
            'ID': 'Model ID',
            'Index': 'Index',
            'Prefix': 'Type',
            'Desc': 'Description'
        }
        df_processed = template.process_data_for_table(df_model, column_mapping)
        
        if df_processed is not None:
            # Generate tables in multiple formats
            results = template.generate_table_multiple_formats(
                df_processed, 
                "model_library_phd",
                "Model Library Data",
                "tab:model_lib"
            )
            
            # Create report
            template.create_comprehensive_report(df_processed, model_library_url, "model_library")
            
            print(f"\n✅ Model Library tables generated:")
            for format_type, path in results.items():
                print(f"   {format_type.upper()}: {path}")
    
    # Example 2: Custom Google Sheet (template for other use cases)
    print("\n📊 Example 2: Custom Sheet Template")
    print("-" * 30)
    print("To use with your own Google Sheet:")
    print("1. Make your sheet publicly viewable")
    print("2. Copy the URL")
    print("3. Update the spreadsheet_url variable")
    print("4. Optionally specify sheet_name if not using default")
    print("5. Adjust column_mapping and filters as needed")
    
    print("\n🎯 Template Usage Instructions:")
    print("-" * 30)
    print("1. Import: from template_phd_table_generator import GoogleSheetTableTemplate")
    print("2. Initialize: template = GoogleSheetTableTemplate()")
    print("3. Download: df = template.download_google_sheet_data(url, sheet_name)")
    print("4. Process: df_processed = template.process_data_for_table(df, column_mapping)")
    print("5. Generate: results = template.generate_table_multiple_formats(df_processed, 'table_name')")
    
    print("\n✅ Template demonstration complete!")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
