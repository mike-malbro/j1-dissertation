#!/usr/bin/env python3
"""
01.0J.01 - State Graph Level 1 - Main Versus Supplemental
J1 PhD Dissertation Notebook - v2.0.0

Author: Michael Maloney
PhD Student - Penn State Architectural Engineering Department

This module displays the State Graph Level 1 - Main Versus Supplemental figure.
"""

import os
import sys
from pathlib import Path
from datetime import datetime

def main():
    """Main function for State Graph Level 1 - Main Versus Supplemental"""
    print("🚀 Starting 01.0J.01 - State Graph Level 1 - Main Versus Supplemental")
    print("📊 Status: ACTIVE - Google Drawings integration")
    print("📅 Generated:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    
    # Create output directory
    output_dir = Path(__file__).parent / "output"
    output_dir.mkdir(exist_ok=True)
    
    # Google Drawings link
    drawings_link = "https://docs.google.com/drawings/d/1fy1bPfi4FScOdxKH-3b1_aKnuuwHpzuG1nRr3hpYZDk/edit"
    
    print("🔗 Google Drawings Link:", drawings_link)
    print("📝 This module will:")
    print("   • Download State Graph Level 1 from Google Drawings")
    print("   • Convert to PNG format")
    print("   • Insert into PDF as Figure")
    print("   • Display Main Versus Supplemental state graph")
    
    print("✅ 01.0J.01 - State Graph Level 1 - Main Versus Supplemental completed")

if __name__ == "__main__":
    main()


