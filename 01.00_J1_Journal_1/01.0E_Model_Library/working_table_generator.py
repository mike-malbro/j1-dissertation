#!/usr/bin/env python3
"""
WORKING Table Generator - Uses matplotlib text rendering instead of broken table system
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from pathlib import Path
import textwrap
import warnings
warnings.filterwarnings('ignore')

def create_working_table(df, output_path, title="Table"):
    """
    Create a table using matplotlib text rendering - actually works!
    """
    
    if df is None or df.empty:
        print("❌ No data to create table from")
        return False
    
    try:
        print(f"📊 Creating WORKING table from DataFrame shape: {df.shape}")
        
        # Create large figure
        fig, ax = plt.subplots(figsize=(20, 14))
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 12)
        ax.axis('off')
        
        # Add title
        ax.text(5, 11.5, title, fontsize=24, fontweight='bold', 
                ha='center', va='center', fontfamily='Arial')
        
        # Table parameters
        start_x = 0.5
        start_y = 10.5
        row_height = 1.2
        col_widths = [4.0, 0.8, 0.8, 4.0]  # Model ID, Index, Type, Description
        col_starts = [start_x, start_x + col_widths[0], start_x + col_widths[0] + col_widths[1], start_x + col_widths[0] + col_widths[1] + col_widths[2]]
        
        # Draw table borders
        # Horizontal lines
        for i in range(len(df) + 2):  # +2 for header and bottom
            y = start_y - (i * row_height)
            ax.plot([start_x, start_x + sum(col_widths)], [y, y], 'k-', linewidth=1.5)
        
        # Vertical lines
        x_pos = start_x
        for width in col_widths:
            ax.plot([x_pos, x_pos], [start_y, start_y - (len(df) + 1) * row_height], 'k-', linewidth=1.5)
            x_pos += width
        ax.plot([x_pos, x_pos], [start_y, start_y - (len(df) + 1) * row_height], 'k-', linewidth=1.5)
        
        # Header row
        headers = ['Model ID', 'Index', 'Type', 'Description']
        for i, header in enumerate(headers):
            ax.text(col_starts[i] + col_widths[i]/2, start_y - row_height/2, header, 
                   fontsize=20, fontweight='bold', ha='center', va='center', 
                   fontfamily='Arial')
        
        # Data rows with PROPER text wrapping
        for row_idx, (_, row) in enumerate(df.iterrows()):
            y_pos = start_y - (row_idx + 2) * row_height
            
            # Model ID with proper wrapping
            model_id = str(row.get('ID', 'N/A'))
            wrapped_model_id = textwrap.fill(model_id, width=35, break_long_words=True, break_on_hyphens=True)
            ax.text(col_starts[0] + 0.1, y_pos - row_height/2, wrapped_model_id, 
                   fontsize=16, ha='left', va='center', fontfamily='Arial',
                   bbox=dict(boxstyle="round,pad=0.1", facecolor="white", alpha=0.8))
            
            # Index
            index = str(row.get('Index', 'N/A'))
            ax.text(col_starts[1] + col_widths[1]/2, y_pos - row_height/2, index, 
                   fontsize=16, ha='center', va='center', fontfamily='Arial')
            
            # Type
            prefix = str(row.get('Prefix', 'N/A'))
            ax.text(col_starts[2] + col_widths[2]/2, y_pos - row_height/2, prefix, 
                   fontsize=16, ha='center', va='center', fontfamily='Arial')
            
            # Description with proper wrapping
            desc = str(row.get('Desc', 'N/A'))
            wrapped_desc = textwrap.fill(desc, width=35, break_long_words=True, break_on_hyphens=True)
            ax.text(col_starts[3] + 0.1, y_pos - row_height/2, wrapped_desc, 
                   fontsize=16, ha='left', va='center', fontfamily='Arial',
                   bbox=dict(boxstyle="round,pad=0.1", facecolor="white", alpha=0.8))
        
        # Save
        output_path = Path(output_path)
        output_path.parent.mkdir(exist_ok=True)
        plt.savefig(output_path, dpi=300, bbox_inches='tight', 
                   facecolor='white', edgecolor='none')
        plt.close()
        
        print(f"✅ WORKING table created: {output_path}")
        return True
        
    except Exception as e:
        print(f"❌ Error creating working table: {e}")
        return False

def create_model_library_table_working(df):
    """
    Create a working model library table
    """
    if df is None or df.empty:
        print("❌ No data to create table from")
        return None
    
    try:
        # Create output path
        output_path = Path(__file__).parent / "output" / "model_library_table_working.png"
        output_path.parent.mkdir(exist_ok=True)
        
        # Generate table
        success = create_working_table(
            df,
            str(output_path),
            title="Model Library Data"
        )
        
        if success:
            return output_path
        else:
            return None
            
    except Exception as e:
        print(f"❌ Error creating working table: {e}")
        return None

# Test function
if __name__ == "__main__":
    # Test data
    test_data = {
        'ID': [
            'mo_01_Data Center_DX cooled_without_ASE_1N_homogenous',
            'mo_02_Data Center_DX cooled_without_ASE_2N_heterogenous',
            'mo_03_Data Center_DX cooled_without_ASE_5N_heterogenous'
        ],
        'Index': ['01', '02', '03'],
        'Prefix': ['mo', 'mo', 'mo'],
        'Desc': [
            'Data Center_DX cooled_without_ASE_1N_homogenous',
            'Data Center_DX cooled_without_ASE_2N_heterogenous', 
            'Data Center_DX cooled_without_ASE_5N_heterogenous'
        ]
    }
    
    df = pd.DataFrame(test_data)
    result = create_model_library_table_working(df)
    
    if result:
        print("✅ Test successful!")
    else:
        print("❌ Test failed!")
