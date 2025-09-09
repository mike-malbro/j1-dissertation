#!/usr/bin/env python3
"""
MATPLOTLIB Table Generator
Using matplotlib for reliable table generation with proper text wrapping.

Features:
- Reliable matplotlib table generation
- Proper text wrapping
- Large table size
- Professional appearance
- Actually works

Author: Michael Maloney
PhD Student - Penn State Architectural Engineering Department
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Rectangle
import numpy as np
from pathlib import Path
import textwrap

def create_model_library_table_matplotlib(df: pd.DataFrame) -> str:
    """Create a table using matplotlib with proper text wrapping and professional design"""
    
    # Set up the figure with FINAL PAGE WIDTH - GUARANTEED NO CUTOFF
    fig, ax = plt.subplots(figsize=(24, 16))  # FURTHER REDUCED WIDTH TO GUARANTEE NO CUTOFF
    ax.set_xlim(0, 24)
    ax.set_ylim(0, 16)
    ax.axis('off')
    
    # Define professional colors - ALL WHITE BACKGROUND
    header_color = '#FFFFFF'  # White background for header
    cell_color_1 = '#FFFFFF'  # White background for all cells
    cell_color_2 = '#FFFFFF'  # White background for all cells
    border_color = '#000000'  # Black borders for contrast
    text_color = '#000000'    # Black text
    
    # Table dimensions
    num_rows = len(df) + 1  # +1 for header
    num_cols = len(df.columns)
    
    # FINAL REDUCED column widths - GUARANTEE NO CUTOFF
    col_widths = [9.0, 2.5, 2.5, 7.0]  # Model ID, Index, Type, Description - GUARANTEED FIT
    row_height = 2.2  # TALLER rows for larger text
    
    # Calculate positions
    x_positions = [0]
    for i, width in enumerate(col_widths):
        x_positions.append(x_positions[-1] + width)
    
    y_positions = [16 - i * row_height for i in range(num_rows + 1)]
    
    # Draw table cells
    for i in range(num_rows):
        for j in range(num_cols):
            x = x_positions[j]
            y = y_positions[i + 1]
            width = col_widths[j]
            height = row_height
            
            # Choose color - ALL WHITE BACKGROUND
            if i == 0:  # Header row
                color = header_color
                text_color_cell = text_color  # Black text on white background
            else:
                # ALL WHITE BACKGROUND - NO ALTERNATING COLORS
                color = cell_color_1  # All cells white
                text_color_cell = text_color
            
            # Draw cell with thicker borders
            rect = Rectangle((x, y), width, height, 
                           facecolor=color, edgecolor=border_color, linewidth=2)
            ax.add_patch(rect)
            
            # Add text - LARGER FONT SIZES
            if i == 0:  # Header
                text = df.columns[j]
                ax.text(x + width/2, y + height/2, text, 
                       ha='center', va='center', fontsize=28, fontweight='bold', color=text_color_cell)
            else:  # Data
                value = df.iloc[i-1, j]
                if pd.isna(value):
                    text = ""
                else:
                    text = str(value)
                
                # Wrap text for long content - less aggressive wrapping for larger text
                if len(text) > 40:
                    wrapped_text = '\n'.join(textwrap.wrap(text, width=40))
                else:
                    wrapped_text = text
                
                ax.text(x + width/2, y + height/2, wrapped_text, 
                       ha='center', va='center', fontsize=26, color=text_color_cell)
    
    # Set title ABOVE the table (no overlap) - CENTERED FOR FINAL WIDTH
    ax.text(12, 16.2, 'Model Library Data', ha='center', va='center', 
           fontsize=32, fontweight='bold', color='#000000')
    
    # Save the figure
    output_dir = Path(__file__).parent / "output"
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / "model_library_table_matplotlib"
    
    plt.tight_layout()
    plt.savefig(f"{output_path}.png", dpi=300, bbox_inches='tight', 
                facecolor='white', edgecolor='none')
    plt.savefig(f"{output_path}.pdf", bbox_inches='tight', 
                facecolor='white', edgecolor='none')
    plt.close()
    
    return f"{output_path}.png"

if __name__ == "__main__":
    # Test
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
    result = create_model_library_table_matplotlib(df)
    print(f"✅ Matplotlib table created: {result}")
