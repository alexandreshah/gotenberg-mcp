# Quick Start Guide

## Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Test the connection:**
   ```bash
   python test_server.py
   ```

## Configure Claude Desktop

Add this to your `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "gotenberg": {
      "command": "python3",
      "args": ["/absolute/path/to/gotenberg-mcp/server.py"]
    }
  }
}
```

**Note:** Replace `/absolute/path/to/gotenberg-mcp/` with the actual path where you cloned this repository.

Then restart Claude Desktop.

## Usage Examples

### Convert a webpage to PDF
```
Convert https://example.com to a PDF and save it as example.pdf
```

### Convert HTML to PDF with custom header
```
Convert this HTML to PDF with a header:
<html><body><h1>My Document</h1><p>Content here</p></body></html>
```

### Merge multiple PDFs
```
Merge document1.pdf and document2.pdf into combined.pdf
```

### Take a webpage screenshot
```
Take a screenshot of https://example.com and save it as screenshot.png
```

### Convert Office document
```
Convert report.docx to PDF as report.pdf
```

## Available Tools

1. **convert_url_to_pdf** - Convert web pages to PDF
2. **convert_html_to_pdf** - Convert HTML content to PDF
3. **convert_markdown_to_pdf** - Convert Markdown to PDF
4. **convert_office_to_pdf** - Convert Office documents to PDF
5. **merge_pdfs** - Merge multiple PDF files
6. **screenshot_url** - Take screenshots of web pages

## Troubleshooting

- **Connection errors**: Ensure Gotenberg is running on localhost:3333
- **Permission errors**: Check that output directories are writable
- **Module not found**: Make sure you're using the correct Python environment

## Test Output

The test script creates sample PDFs in the `test_output/` directory:
- `example.pdf` - Converted from https://example.com
- `html_test.pdf` - Generated from HTML content
