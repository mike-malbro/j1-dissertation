#!/usr/bin/env python3
"""
Table of Contents Generator - 00.0B
Michael Logan Maloney PhD Dissertation Notebook
Table of Contents generator based on active modules
"""

import os
import sys
import json
import yaml
from datetime import datetime
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

def wrap_text(text, max_chars):
    """Wrap text to specified character limit"""
    if len(text) <= max_chars:
        return text
    
    words = text.split()
    lines = []
    current_line = ""
    
    for word in words:
        if len(current_line + " " + word) <= max_chars:
            if current_line:
                current_line += " " + word
            else:
                current_line = word
        else:
            if current_line:
                lines.append(current_line)
                current_line = word
            else:
                lines.append(word[:max_chars])
                current_line = word[max_chars:]
    
    if current_line:
        lines.append(current_line)
    
    return "\n".join(lines)

def load_config():
    """Load configuration from config.yaml"""
    config_file = Path("config.yaml")
    if config_file.exists():
        with open(config_file, 'r') as f:
            return yaml.safe_load(f)
    return {}

def get_active_modules():
    """Get list of active modules from module_inputs.json"""
    try:
        config_file = Path(__file__).parent / ".." / ".." / "module_inputs.json"
        if config_file.exists():
            with open(config_file, 'r') as f:
                module_config = json.load(f)
            
            # Get the modules from the correct structure
            if 'modules' in module_config:
                modules_data = module_config['modules']
            else:
                modules_data = module_config
            
            # Filter only active modules
            active_modules = {}
            for module_id, module_info in modules_data.items():
                if module_id == 'main.py':
                    continue
                if module_info.get('active', False):
                    active_modules[module_id] = {
                        'name': module_info.get('name', 'Unknown'),
                        'type': module_info.get('type', 'Unknown'),
                        'active': True
                    }
            
            return active_modules
        else:
            print(f"⚠️ module_inputs.json not found at {config_file}")
            return {}
            
    except Exception as e:
        print(f"⚠️ Error loading module config: {e}")
        return {}

def generate_table_of_contents():
    """Generate a professional table of contents"""
    
    # Create output directory
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    
    # Generate timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Get active modules
    active_modules = get_active_modules()
    
    # Create output file
    output_file = output_dir / f"table_of_contents_00.0B_{timestamp}.pdf"
    
    with PdfPages(output_file) as pdf:
        # Create first page
        fig = plt.figure(figsize=(8.5, 11), facecolor='white')
        ax = fig.add_subplot(111)
        ax.set_xlim(0, 8.5)
        ax.set_ylim(0, 11)
        ax.axis('off')
        
        # Title
        title_text = "Table of Contents"
        ax.text(4.25, 10.5, title_text, fontsize=14, fontweight='normal',
                ha='center', va='center', fontfamily='Arial')

        subtitle_text = "Michael Logan Maloney PhD Dissertation Notebook"
        ax.text(4.25, 10, subtitle_text, fontsize=14, fontweight='normal',
                ha='center', va='center', fontfamily='Arial')

        # Generate TOC entries
        y_position = 9.5  # Start higher to give more space
        page_number = 1
        current_page = 1

        # Group modules by their main module
        main_modules = {}
        for module_id, module_info in active_modules.items():
            if module_id == 'main.py':
                continue

            main_id_prefix = module_id.split('.')[0]
            main_id = main_id_prefix + '.00' # Assuming main modules end with .00

            # Handle cases where the main module itself is listed (e.g., 00.00)
            if module_id == main_id:
                if main_id not in main_modules:
                    main_modules[main_id] = []
                main_modules[main_id].insert(0, (module_id, module_info)) # Ensure main module is first
            else:
                if main_id not in main_modules:
                    main_modules[main_id] = []
                main_modules[main_id].append((module_id, module_info))

        # Sort main modules by ID
        sorted_main_modules = sorted(main_modules.items())

        for main_id, submodules in sorted_main_modules:
            # Check if we need a new page
            if y_position < 1.5:  # Leave more space at bottom
                # Save current page and start new one
                pdf.savefig(fig, dpi=300)
                plt.close()
                current_page += 1
                
                # Create next page
                fig = plt.figure(figsize=(8.5, 11), facecolor='white')
                ax = fig.add_subplot(111)
                ax.set_xlim(0, 8.5)
                ax.set_ylim(0, 11)
                ax.axis('off')
                
                # Page header
                ax.text(4.25, 10.5, f"Table of Contents (Page {current_page})", fontsize=14, fontweight='normal',
                        ha='center', va='center', fontfamily='Arial')
                ax.text(4.25, 10, "Michael Logan Maloney PhD Dissertation Notebook", fontsize=14, fontweight='normal',
                        ha='center', va='center', fontfamily='Arial')
                
                y_position = 9.5

            # Add main module
            main_module_info = active_modules.get(main_id, {'name': 'Unknown', 'type': 'Module'})
            main_text = f"{main_id} {main_module_info['name']}"
            wrapped_main_text = wrap_text(main_text, 60)  # 60 character limit
            ax.text(0.5, y_position, wrapped_main_text, fontsize=14, fontweight='normal',
                    ha='left', va='center', fontfamily='Arial')
            ax.text(7.5, y_position, str(page_number), fontsize=14, fontweight='normal',
                    ha='right', va='center', fontfamily='Arial')
            y_position -= 0.4
            page_number += 1

            # Add submodules
            # Sort submodules to ensure consistent order
            sorted_submodules = sorted([s for s in submodules if s[0] != main_id])
            for sub_id, sub_info in sorted_submodules:
                # Check if we need a new page
                if y_position < 1.5:
                    # Save current page and start new one
                    pdf.savefig(fig, dpi=300)
                    plt.close()
                    current_page += 1
                    
                    # Create next page
                    fig = plt.figure(figsize=(8.5, 11), facecolor='white')
                    ax = fig.add_subplot(111)
                    ax.set_xlim(0, 8.5)
                    ax.set_ylim(0, 11)
                    ax.axis('off')
                    
                    # Page header
                    ax.text(4.25, 10.5, f"Table of Contents (Page {current_page})", fontsize=14, fontweight='normal',
                            ha='center', va='center', fontfamily='Arial')
                    ax.text(4.25, 10, "Michael Logan Maloney PhD Dissertation Notebook", fontsize=14, fontweight='normal',
                            ha='center', va='center', fontfamily='Arial')
                    
                    y_position = 9.5
                
                sub_text = f"  {sub_id} {sub_info['name']}"
                wrapped_sub_text = wrap_text(sub_text, 55)  # 55 character limit for submodules
                ax.text(0.5, y_position, wrapped_sub_text, fontsize=14, fontweight='normal',
                        ha='left', va='center', fontfamily='Arial')
                ax.text(7.5, y_position, str(page_number), fontsize=14, fontweight='normal',
                        ha='right', va='center', fontfamily='Arial')
                y_position -= 0.3
                page_number += 1

            y_position -= 0.2  # Extra space between main modules

        # Footer information
        footer_text = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        ax.text(4.25, 0.5, footer_text, fontsize=10, fontweight='normal',
                ha='center', va='center', fontfamily='Arial')

        # Page number
        ax.text(4.25, 0.3, str(current_page), fontsize=14, fontweight='normal',
                ha='center', va='center', fontfamily='Arial')

        # Module identifier
        module_text = "Module: 00.0B - Table of Contents Generator"
        ax.text(4.25, 0.1, module_text, fontsize=10, fontweight='normal',
                ha='center', va='center', fontfamily='Arial')
        
        # Save the final page
        pdf.savefig(fig, dpi=300)
    
    plt.close()
    
    print(f"✅ Table of contents generated: {output_file}")
    return str(output_file)

def main():
    """Main function to generate table of contents"""
    print("📋 Generating Table of Contents...")
    
    try:
        output_file = generate_table_of_contents()
        print(f"📄 Table of contents created successfully: {output_file}")
        return True
    except Exception as e:
        print(f"❌ Error generating table of contents: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
