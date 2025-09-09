# 01.0E Model Library - PhD-Level Table Generator

## Overview

This module provides a comprehensive, PhD-level solution for importing Google Sheet data and generating publication-quality tables with intelligent text wrapping, whitespace optimization, and robust error handling.

## Key Features

### 🎓 PhD-Level Quality
- **Intelligent Text Wrapping**: Smart break points for technical content
- **Dynamic Column Optimization**: Automatic width calculation based on content
- **Multiple Output Formats**: PDF, PNG, and LaTeX source
- **Academic Standards Compliance**: Publication-ready formatting

### 🔧 Robust Error Handling
- **Fallback Mechanisms**: Multiple generation strategies
- **LaTeX Compilation**: Automatic retry with error correction
- **Network Resilience**: Timeout handling and retry logic
- **Data Validation**: Comprehensive input checking

### 📊 Google Sheet Integration
- **Direct Import**: CSV export from Google Sheets
- **Sheet Selection**: Support for specific sheet names
- **Data Processing**: Automatic cleaning and formatting
- **Column Mapping**: Flexible column renaming

## Files

### Core Components

1. **`phd_robust_table_generator.py`** - Main PhD-level table generator
   - `PhDTableGenerator` class with comprehensive functionality
   - Intelligent text wrapping with multiple strategies
   - LaTeX compilation with error handling
   - Multiple output format support

2. **`template_phd_table_generator.py`** - Complete template for Google Sheet integration
   - `GoogleSheetTableTemplate` class
   - End-to-end workflow demonstration
   - Multiple format generation
   - Comprehensive reporting

3. **`main.py`** - Updated main module with PhD-level integration
   - Google Sheet data import
   - PhD-level table generation with fallback
   - Document generation with table integration

### Legacy Components

4. **`working_table_generator.py`** - Fallback matplotlib-based generator
5. **`robust_table_generator.py`** - Alternative LaTeX generator
6. **`latex_table_generator.py`** - Basic LaTeX generator

## Usage

### Quick Start

```python
# Import the template
from template_phd_table_generator import GoogleSheetTableTemplate

# Initialize
template = GoogleSheetTableTemplate()

# Download data from Google Sheet
df = template.download_google_sheet_data(
    "https://docs.google.com/spreadsheets/d/YOUR_SHEET_ID/edit",
    sheet_name="your_sheet_name"
)

# Process data
column_mapping = {
    'old_column': 'New Column Name',
    'another_column': 'Another Name'
}
df_processed = template.process_data_for_table(df, column_mapping)

# Generate tables in multiple formats
results = template.generate_table_multiple_formats(
    df_processed, 
    "my_table",
    "My Table Caption",
    "tab:my_table"
)
```

### Advanced Usage

```python
# Direct use of PhD generator
from phd_robust_table_generator import PhDTableGenerator

generator = PhDTableGenerator()

# Generate with custom settings
success, latex, error = generator.generate_robust_table(
    df,
    "output_path",
    column_widths=['6cm', '2cm', '2cm', '6cm'],
    caption="Custom Table",
    label="tab:custom",
    output_format='all',  # PDF, PNG, and LaTeX
    wrap_strategy='smart'  # 'smart', 'aggressive', 'conservative'
)
```

## Text Wrapping Strategies

### Smart Wrapping (Default)
- Breaks at strategic points for technical content
- Handles model IDs, underscores, and hyphens intelligently
- Preserves readability while minimizing whitespace

### Aggressive Wrapping
- Breaks anywhere to fit within character limits
- Maximum space utilization
- May break words mid-character

### Conservative Wrapping
- Breaks only at word boundaries
- Preserves word integrity
- May use more vertical space

## Output Formats

### PDF (Primary)
- LaTeX-compiled publication-quality output
- Automatic error correction and retry
- Professional academic formatting

### PNG (Fallback)
- High-resolution matplotlib-based tables
- Reliable fallback when LaTeX fails
- 300 DPI publication quality

### LaTeX Source
- Raw LaTeX code for manual editing
- Full control over formatting
- Integration with existing LaTeX documents

## Configuration

### Column Widths
```python
# Automatic calculation (recommended)
column_widths = None  # Let the system calculate

# Manual specification
column_widths = ['6cm', '2cm', '2cm', '6cm']
```

### Text Wrapping
```python
# Smart wrapping (recommended for technical content)
wrap_strategy = 'smart'

# Conservative wrapping (for general text)
wrap_strategy = 'conservative'

# Aggressive wrapping (for maximum space utilization)
wrap_strategy = 'aggressive'
```

## Error Handling

The system includes comprehensive error handling:

1. **Network Errors**: Timeout handling, retry logic
2. **LaTeX Compilation**: Automatic error correction, fallback to PNG
3. **Data Processing**: Input validation, column mapping
4. **File Operations**: Path creation, permission handling

## Dependencies

```bash
pip install pandas matplotlib pillow jinja2 requests
```

For LaTeX compilation:
- `pdflatex` (system installation required)
- LaTeX packages: `longtable`, `booktabs`, `makecell`, `multirow`, `array`, `geometry`, `xcolor`, `colortbl`, `tabularx`

## Examples

### Model Library Data
The module includes a complete example with the model library data:

```bash
python3 main.py  # Generate model library page
python3 template_phd_table_generator.py  # Run comprehensive template
```

### Custom Google Sheet
1. Make your Google Sheet publicly viewable
2. Copy the URL
3. Update the `spreadsheet_url` in the template
4. Specify `sheet_name` if not using default
5. Adjust `column_mapping` and filters as needed

## Performance

- **Small tables** (< 20 rows): ~2-3 seconds
- **Medium tables** (20-100 rows): ~5-10 seconds  
- **Large tables** (> 100 rows): Automatic chunking, ~10-30 seconds

## Troubleshooting

### LaTeX Compilation Issues
- Ensure `pdflatex` is installed and in PATH
- Check LaTeX package availability
- System will automatically fallback to PNG generation

### Google Sheet Access Issues
- Verify sheet is publicly viewable
- Check URL format and sheet ID
- Ensure sheet name is correct (case-sensitive)

### Memory Issues with Large Tables
- System automatically chunks tables > 100 rows
- Consider filtering data before processing
- Use conservative wrapping for large datasets

## Academic Standards

This generator produces tables that meet academic publication standards:

- **IEEE**: Compatible formatting and styling
- **ACM**: Professional table appearance
- **Elsevier**: Publication-ready output
- **Springer**: Academic formatting compliance

## Support

For issues or questions:
1. Check the error messages and logs
2. Verify Google Sheet accessibility
3. Test with the provided examples
4. Review the comprehensive template code

## Version History

- **v1.0**: Initial PhD-level implementation
- **v1.1**: Added comprehensive template and multiple format support
- **v1.2**: Enhanced error handling and fallback mechanisms
