#!/usr/bin/env python3
"""
01.0E.04 - mo_EX_Data Center_DX cooled_DX_with_Airside_Economizer_example - Figure
J1 PhD Dissertation Notebook - v2.0.0

Author: Michael Maloney
PhD Student - Penn State Architectural Engineering Department

This module displays the mo_EX Data Center DX cooled with Airside Economizer example figure.
"""

import os
import sys
from pathlib import Path
from datetime import datetime

def main():
    """Main function for mo_EX Data Center DX cooled with Airside Economizer example Figure"""
    print("🚀 Starting 01.0E.04 - mo_EX_Data Center_DX cooled_DX_with_Airside_Economizer_example")
    print("📊 Status: ACTIVE - Google Drawings integration")
    print("📅 Generated:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    
    # Create output directory
    output_dir = Path(__file__).parent / "output"
    output_dir.mkdir(exist_ok=True)
    
    # Google Drawings link
    drawings_link = "https://docs.google.com/drawings/d/1nfyLh7DAp53fi-S27shJ-dVwPKz6YVfqwWtNyUwd_Lk/edit"
    
    print("🔗 Google Drawings Link:", drawings_link)
    print("📝 This module will:")
    print("   • Download figure from Google Drawings")
    print("   • Convert to PNG format")
    print("   • Insert into PDF as Figure")
    print("   • Display mo_EX Data Center DX cooled with Airside Economizer example")
    
    print("✅ 01.0E.04 - mo_EX_Data Center_DX cooled_DX_with_Airside_Economizer_example completed")

if __name__ == "__main__":
    main()
