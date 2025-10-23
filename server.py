#!/usr/bin/env python3
"""
Gotenberg MCP Server
A Model Context Protocol server for Gotenberg document conversion API
"""

import asyncio
import json
import base64
from pathlib import Path
from typing import Optional, Sequence
import httpx
from mcp.server import Server
from mcp.types import Tool, TextContent
from pydantic import BaseModel, Field

# Gotenberg server configuration
GOTENBERG_URL = "http://localhost:3333"

app = Server("gotenberg")


class ConvertUrlParams(BaseModel):
    """Parameters for converting a URL to PDF"""
    url: str = Field(description="URL of the webpage to convert to PDF")
    output_path: str = Field(description="Path where the PDF should be saved")
    landscape: bool = Field(default=False, description="Use landscape orientation")
    page_ranges: Optional[str] = Field(default=None, description="Page ranges to print, e.g., '1-3, 5'")
    scale: Optional[float] = Field(default=None, description="Scale of the webpage rendering (0.1 to 2.0)")


class ConvertHtmlParams(BaseModel):
    """Parameters for converting HTML to PDF"""
    html_content: str = Field(description="HTML content to convert to PDF")
    output_path: str = Field(description="Path where the PDF should be saved")
    landscape: bool = Field(default=False, description="Use landscape orientation")
    header_html: Optional[str] = Field(default=None, description="HTML content for page header")
    footer_html: Optional[str] = Field(default=None, description="HTML content for page footer")


class ConvertMarkdownParams(BaseModel):
    """Parameters for converting Markdown to PDF"""
    markdown_content: str = Field(description="Markdown content to convert to PDF")
    output_path: str = Field(description="Path where the PDF should be saved")
    landscape: bool = Field(default=False, description="Use landscape orientation")
    css_content: Optional[str] = Field(default=None, description="Custom CSS styling")


class ConvertOfficeParams(BaseModel):
    """Parameters for converting Office documents to PDF"""
    file_path: str = Field(description="Path to the Office document (DOCX, XLSX, PPTX, etc.)")
    output_path: str = Field(description="Path where the PDF should be saved")
    merge: bool = Field(default=False, description="If multiple files provided, merge into single PDF")
    pdfa: Optional[str] = Field(default=None, description="Convert to PDF/A format (e.g., 'PDF/A-1b', 'PDF/A-2b', 'PDF/A-3b')")


class MergePdfsParams(BaseModel):
    """Parameters for merging multiple PDFs"""
    pdf_paths: list[str] = Field(description="List of PDF file paths to merge")
    output_path: str = Field(description="Path where the merged PDF should be saved")


class ScreenshotUrlParams(BaseModel):
    """Parameters for taking a screenshot of a URL"""
    url: str = Field(description="URL of the webpage to screenshot")
    output_path: str = Field(description="Path where the screenshot should be saved")
    format: str = Field(default="png", description="Screenshot format: 'png', 'jpeg', or 'webp'")
    quality: Optional[int] = Field(default=None, description="Image quality (0-100, for JPEG/WebP)")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available Gotenberg conversion tools"""
    return [
        Tool(
            name="convert_url_to_pdf",
            description="Convert a web page URL to PDF using Chromium rendering",
            inputSchema=ConvertUrlParams.model_json_schema(),
        ),
        Tool(
            name="convert_html_to_pdf",
            description="Convert HTML content to PDF using Chromium rendering. Supports custom headers and footers.",
            inputSchema=ConvertHtmlParams.model_json_schema(),
        ),
        Tool(
            name="convert_markdown_to_pdf",
            description="Convert Markdown content to PDF using Chromium rendering",
            inputSchema=ConvertMarkdownParams.model_json_schema(),
        ),
        Tool(
            name="convert_office_to_pdf",
            description="Convert Office documents (Word, Excel, PowerPoint) to PDF using LibreOffice",
            inputSchema=ConvertOfficeParams.model_json_schema(),
        ),
        Tool(
            name="merge_pdfs",
            description="Merge multiple PDF files into a single PDF document",
            inputSchema=MergePdfsParams.model_json_schema(),
        ),
        Tool(
            name="screenshot_url",
            description="Take a screenshot of a web page URL",
            inputSchema=ScreenshotUrlParams.model_json_schema(),
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> Sequence[TextContent]:
    """Handle tool calls for Gotenberg operations"""
    try:
        if name == "convert_url_to_pdf":
            params = ConvertUrlParams(**arguments)
            result = await convert_url_to_pdf(params)
            return [TextContent(type="text", text=result)]

        elif name == "convert_html_to_pdf":
            params = ConvertHtmlParams(**arguments)
            result = await convert_html_to_pdf(params)
            return [TextContent(type="text", text=result)]

        elif name == "convert_markdown_to_pdf":
            params = ConvertMarkdownParams(**arguments)
            result = await convert_markdown_to_pdf(params)
            return [TextContent(type="text", text=result)]

        elif name == "convert_office_to_pdf":
            params = ConvertOfficeParams(**arguments)
            result = await convert_office_to_pdf(params)
            return [TextContent(type="text", text=result)]

        elif name == "merge_pdfs":
            params = MergePdfsParams(**arguments)
            result = await merge_pdfs(params)
            return [TextContent(type="text", text=result)]

        elif name == "screenshot_url":
            params = ScreenshotUrlParams(**arguments)
            result = await screenshot_url(params)
            return [TextContent(type="text", text=result)]

        else:
            return [TextContent(type="text", text=f"Unknown tool: {name}")]

    except Exception as e:
        return [TextContent(type="text", text=f"Error: {str(e)}")]


async def convert_url_to_pdf(params: ConvertUrlParams) -> str:
    """Convert a URL to PDF"""
    async with httpx.AsyncClient(timeout=60.0) as client:
        # Use files dict to send as multipart/form-data
        files = {"url": (None, params.url)}

        if params.landscape:
            files["landscape"] = (None, "true")
        if params.page_ranges:
            files["nativePageRanges"] = (None, params.page_ranges)
        if params.scale:
            files["scale"] = (None, str(params.scale))

        response = await client.post(
            f"{GOTENBERG_URL}/forms/chromium/convert/url",
            files=files
        )
        response.raise_for_status()

        # Save the PDF
        output_path = Path(params.output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(response.content)

        return f"Successfully converted URL to PDF: {params.output_path}"


async def convert_html_to_pdf(params: ConvertHtmlParams) -> str:
    """Convert HTML content to PDF"""
    async with httpx.AsyncClient(timeout=60.0) as client:
        files = {"index.html": ("index.html", params.html_content, "text/html")}

        if params.landscape:
            files["landscape"] = (None, "true")

        if params.header_html:
            files["header.html"] = ("header.html", params.header_html, "text/html")

        if params.footer_html:
            files["footer.html"] = ("footer.html", params.footer_html, "text/html")

        response = await client.post(
            f"{GOTENBERG_URL}/forms/chromium/convert/html",
            files=files
        )
        response.raise_for_status()

        # Save the PDF
        output_path = Path(params.output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(response.content)

        return f"Successfully converted HTML to PDF: {params.output_path}"


async def convert_markdown_to_pdf(params: ConvertMarkdownParams) -> str:
    """Convert Markdown content to PDF"""
    async with httpx.AsyncClient(timeout=60.0) as client:
        # Gotenberg markdown route requires:
        # 1. An index.html file with template that references the .md file
        # 2. A .md file with the actual markdown content

        # Create the HTML template that will render the markdown
        html_template = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>Document</title>
  </head>
  <body>
    {{ toHTML "content.md" }}
  </body>
</html>"""

        files = {
            "index.html": ("index.html", html_template, "text/html"),
            "content.md": ("content.md", params.markdown_content, "text/markdown")
        }

        if params.landscape:
            files["landscape"] = (None, "true")

        if params.css_content:
            files["style.css"] = ("style.css", params.css_content, "text/css")

        response = await client.post(
            f"{GOTENBERG_URL}/forms/chromium/convert/markdown",
            files=files
        )
        response.raise_for_status()

        # Save the PDF
        output_path = Path(params.output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(response.content)

        return f"Successfully converted Markdown to PDF: {params.output_path}"


async def convert_office_to_pdf(params: ConvertOfficeParams) -> str:
    """Convert Office documents to PDF"""
    async with httpx.AsyncClient(timeout=120.0) as client:
        file_path = Path(params.file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {params.file_path}")

        with open(file_path, "rb") as f:
            files = {file_path.name: (file_path.name, f.read())}

        if params.merge:
            files["merge"] = (None, "true")
        if params.pdfa:
            files["pdfa"] = (None, params.pdfa)

        response = await client.post(
            f"{GOTENBERG_URL}/forms/libreoffice/convert",
            files=files
        )
        response.raise_for_status()

        # Save the PDF
        output_path = Path(params.output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(response.content)

        return f"Successfully converted Office document to PDF: {params.output_path}"


async def merge_pdfs(params: MergePdfsParams) -> str:
    """Merge multiple PDFs into one"""
    async with httpx.AsyncClient(timeout=120.0) as client:
        files = {}

        for i, pdf_path in enumerate(params.pdf_paths):
            path = Path(pdf_path)
            if not path.exists():
                raise FileNotFoundError(f"PDF file not found: {pdf_path}")

            with open(path, "rb") as f:
                # Use numbered filenames to control merge order
                files[f"{i:03d}_{path.name}"] = (path.name, f.read(), "application/pdf")

        response = await client.post(
            f"{GOTENBERG_URL}/forms/pdfengines/merge",
            files=files
        )
        response.raise_for_status()

        # Save the merged PDF
        output_path = Path(params.output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(response.content)

        return f"Successfully merged {len(params.pdf_paths)} PDFs into: {params.output_path}"


async def screenshot_url(params: ScreenshotUrlParams) -> str:
    """Take a screenshot of a URL"""
    async with httpx.AsyncClient(timeout=60.0) as client:
        files = {
            "url": (None, params.url),
            "format": (None, params.format)
        }

        if params.quality:
            files["quality"] = (None, str(params.quality))

        response = await client.post(
            f"{GOTENBERG_URL}/forms/chromium/screenshot/url",
            files=files
        )
        response.raise_for_status()

        # Save the screenshot
        output_path = Path(params.output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(response.content)

        return f"Successfully captured screenshot: {params.output_path}"


async def main():
    """Run the MCP server"""
    from mcp.server.stdio import stdio_server

    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
