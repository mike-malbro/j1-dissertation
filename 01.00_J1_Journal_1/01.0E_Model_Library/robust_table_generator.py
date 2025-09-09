#!/usr/bin/env python3
"""
Robust Professional Table Generator
Creates publication-quality tables with proper text wrapping and formatting.
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from pathlib import Path
import textwrap
import warnings
warnings.filterwarnings('ignore')

def create_professional_table(df, output_path, title="Table", figsize=(16, 10)):
    """
    Create a robust, professional table with proper text wrapping
    
    Args:
        df: Pandas DataFrame
        output_path: Output image path
        title: Table title
        figsize: Figure size tuple
    
    Returns:
        bool: Success flag
    """
    
    if df is None or df.empty:
        print("❌ No data to create table from")
        return False
    
    try:
        print(f"📊 Creating professional table from DataFrame shape: {df.shape}")
        
        # Process data with intelligent text wrapping
        df_processed = df.copy()
        
        # Apply text wrapping to string columns
        for col in df_processed.columns:
            if df_processed[col].dtype == 'object':
                df_processed[col] = df_processed[col].apply(
                    lambda x: wrap_text_intelligently(str(x), max_width=40)
                )
        
        # Create figure
        fig, ax = plt.subplots(figsize=figsize)
        ax.axis('tight')
        ax.axis('off')
        
        # Prepare table data
        table_data = []
        for _, row in df_processed.iterrows():
            table_data.append([str(cell) for cell in row])
        
        # Create table
        table = ax.table(
            cellText=table_data,
            colLabels=list(df_processed.columns),
            cellLoc='left',
            loc='center',
            bbox=[0, 0, 1, 1]
        )
        
        # Set column widths based on content
        num_cols = len(df_processed.columns)
        col_widths = [1.0/num_cols] * num_cols  # Equal width distribution
        
        for i, width in enumerate(col_widths):
            for j in range(len(table_data) + 1):
                table[(j, i)].set_width(width)
        
        # Professional styling with MASSIVE fonts
        table.auto_set_font_size(False)
        table.set_fontsize(32)  # MASSIVE base font
        
        # Style header with LARGE fonts
        for i in range(len(df_processed.columns)):
            table[(0, i)].set_facecolor('#f8f9fa')
            table[(0, i)].set_text_props(weight='bold', color='black', 
                                        family='Arial', size=36)  # MASSIVE header
            table[(0, i)].set_edgecolor('black')
            table[(0, i)].set_linewidth(2.0)
            table[(0, i)].set_height(0.25)  # Even taller for wrapped text
        
        # Style data rows
        for i in range(1, len(table_data) + 1):
            for j in range(len(df_processed.columns)):
                # Alternate row colors
                if i % 2 == 0:
                    table[(i, j)].set_facecolor('#ffffff')
                else:
                    table[(i, j)].set_facecolor('#f8f9fa')
                
                table[(i, j)].set_text_props(weight='normal', color='black', 
                                            family='Arial', size=30)  # MASSIVE data text
                table[(i, j)].set_edgecolor('#dee2e6')
                table[(i, j)].set_linewidth(1.0)
                table[(i, j)].set_height(0.25)  # Even taller for wrapped text
        
        # Add title
        if title:
            fig.suptitle(title, fontsize=16, fontweight='bold', y=0.95)
        
        # Tight layout
        plt.tight_layout()
        
        # Save
        output_path = Path(output_path)
        output_path.parent.mkdir(exist_ok=True)
        plt.savefig(output_path, dpi=300, bbox_inches='tight', 
                   facecolor='white', edgecolor='none')
        plt.close()
        
        print(f"✅ Professional table created: {output_path}")
        return True
        
    except Exception as e:
        print(f"❌ Error creating professional table: {e}")
        return False

def wrap_text_intelligently(text, max_width=25):
    """
    Intelligently wrap text with proper line breaks for matplotlib tables
    """
    if len(text) <= max_width:
        return text
    
    # Break at strategic points for model IDs
    if 'Data Center' in text:
        # Break after "mo_XX_" and before "Data Center"
        parts = text.split('Data Center')
        if len(parts) == 2:
            return f"{parts[0]}Data\nCenter{parts[1]}"
    
    # Break at underscores for long technical names
    if '_' in text and len(text) > max_width:
        # Find the best break point
        words = text.split('_')
        if len(words) >= 3:
            # Break after the first two parts
            first_part = '_'.join(words[:2])
            rest_part = '_'.join(words[2:])
            return f"{first_part}_\n{rest_part}"
    
    # Fallback: break at word boundaries
    words = text.split()
    lines = []
    current_line = []
    current_length = 0
    
    for word in words:
        if current_length + len(word) + 1 <= max_width:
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

def create_model_library_table_robust(df):
    """
    Create a robust model library table
    """
    if df is None or df.empty:
        print("❌ No data to create table from")
        return None
    
    try:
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
        output_path = Path(__file__).parent / "output" / "model_library_table_robust.png"
        output_path.parent.mkdir(exist_ok=True)
        
        # Generate table with MASSIVE figure size for massive text
        success = create_professional_table(
            df_clean,
            str(output_path),
            title="Model Library Data",
            figsize=(32, 24)  # MASSIVE for massive text
        )
        
        if success:
            return output_path
        else:
            return None
            
    except Exception as e:
        print(f"❌ Error creating robust table: {e}")
        return None

# Test function
if __name__ == "__main__":
    # Test data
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
    result = create_model_library_table_robust(df)
    
    if result:
        print("✅ Test successful!")
    else:
        print("❌ Test failed!")
