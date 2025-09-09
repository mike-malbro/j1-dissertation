# Project Configuration - PhD Dissertation Notebook

## Project Overview
**Main Goal**: Develop a comprehensive, automated PhD Dissertation Notebook system that generates professional PDF documents with integrated Google Drive assets, real-time data processing, and modular architecture.

**Project Type**: Academic Research Documentation System
**Target Users**: PhD students, researchers, academic institutions
**Output**: Professional PDF documents suitable for dissertation submission

## Tech Stack
- **Primary Language**: Python 3.8+
- **Document Generation**: Matplotlib, PyPDF2, PIL (Pillow)
- **Data Processing**: Pandas, NumPy
- **Google Drive Integration**: Google Drive API, requests
- **Configuration**: YAML, JSON
- **Version Control**: Git/GitHub
- **Testing**: Python unittest framework
- **Documentation**: Markdown

## Critical Patterns & Conventions

### File Structure
```
MLM J1 - Michael Maloneys First Journal Paper/
├── cursorkleosr/           # Cursor rules and configuration
├── modules/                # Reusable Python modules
├── data/                   # Data storage and processing
├── output/                 # Generated PDFs and assets
├── downloads/              # Downloaded Google Drive assets
├── config.yaml            # Global configuration
├── module_inputs.json     # Module definitions and status
└── main.py                # Main execution script
```

### Module Naming Convention
- **Format**: `XX.YY_Module_Name` (e.g., `01.00_J1_Journal_1`)
- **Submodules**: `XX.YY.ZZ_Submodule_Name` (e.g., `01.0A_Abstract`)
- **Legacy**: `legacy/` directory for deprecated modules

### Code Standards
- **Functions**: Descriptive names, docstrings, type hints where possible
- **Classes**: PascalCase, clear inheritance patterns
- **Variables**: snake_case, descriptive names
- **Constants**: UPPER_CASE, defined at module level
- **Error Handling**: Comprehensive try-catch blocks with meaningful error messages

### Data Processing Rules
- **Never hardcode values** - always use configuration files
- **Download fresh data** - never rely on cached files
- **Robust error handling** - graceful degradation for missing data
- **Professional output** - publication-quality figures and tables

### Google Drive Integration
- **Asset URLs**: Must be clickable hyperlinks in PDFs
- **Image conversion**: Convert Google Drawings to PNG/JPG as needed
- **Data freshness**: Always download latest data from sheets
- **Error handling**: Fallback for inaccessible assets

### PDF Generation
- **Page size**: 8.5 x 11 inches
- **Fonts**: Arial for consistency
- **Quality**: 300 DPI for images
- **Structure**: Modular pages with proper numbering
- **Integration**: Merge all modules into final PDF

## Key Limitations & Constraints
- **No hardcoded values** - all configuration must be external
- **Professional quality** - output must meet academic standards
- **Modular design** - each component must be independently testable
- **Error resilience** - system must handle missing/invalid data gracefully
- **Version control** - all changes must be committed to GitHub
- **Performance** - must handle large datasets efficiently

## Success Criteria
- ✅ Generates professional PDF documents
- ✅ Integrates Google Drive assets seamlessly
- ✅ Processes real-time data from spreadsheets
- ✅ Maintains consistent formatting across modules
- ✅ Handles errors gracefully without crashing
- ✅ Produces publication-quality output
- ✅ Maintains clean, readable codebase
- ✅ Supports version control and collaboration

## Development Philosophy
- **Academic rigor**: Code quality must match academic standards
- **User experience**: Clear, concise output and error messages
- **Maintainability**: Clean, well-documented code
- **Extensibility**: Easy to add new modules and features
- **Reliability**: Robust error handling and data validation
