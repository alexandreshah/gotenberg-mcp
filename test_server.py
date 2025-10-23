#!/usr/bin/env python3
"""
Test script for Gotenberg MCP Server
Run this to verify the server can connect to Gotenberg
"""

import asyncio
import httpx
from pathlib import Path

GOTENBERG_URL = "http://localhost:3333"


async def test_gotenberg_connection():
    """Test basic connection to Gotenberg"""
    print("Testing Gotenberg connection...")
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{GOTENBERG_URL}/health")
            if response.status_code == 200:
                print("✓ Gotenberg is running and accessible")
                return True
            else:
                print(f"✗ Gotenberg returned status code: {response.status_code}")
                return False
    except Exception as e:
        print(f"✗ Failed to connect to Gotenberg: {e}")
        print(f"  Make sure Gotenberg is running on {GOTENBERG_URL}")
        print(f"  Start it with: docker run --rm -p 3333:3000 gotenberg/gotenberg:8")
        return False


async def test_url_conversion():
    """Test URL to PDF conversion"""
    print("\nTesting URL to PDF conversion...")
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Use files dict to send as multipart/form-data
            files = {"url": (None, "https://example.com")}
            response = await client.post(
                f"{GOTENBERG_URL}/forms/chromium/convert/url",
                files=files
            )
            response.raise_for_status()

            # Save test PDF
            output_path = Path("test_output/example.pdf")
            output_path.parent.mkdir(exist_ok=True)
            output_path.write_bytes(response.content)

            print(f"✓ Successfully converted URL to PDF: {output_path}")
            print(f"  PDF size: {len(response.content)} bytes")
            return True
    except Exception as e:
        print(f"✗ URL conversion failed: {e}")
        return False


async def test_html_conversion():
    """Test HTML to PDF conversion"""
    print("\nTesting HTML to PDF conversion...")
    try:
        html_content = """
        <!DOCTYPE html>
        <html>
        <head><title>Test</title></head>
        <body>
            <h1>Hello from Gotenberg MCP!</h1>
            <p>This is a test PDF generated from HTML.</p>
        </body>
        </html>
        """

        async with httpx.AsyncClient(timeout=30.0) as client:
            files = {"index.html": ("index.html", html_content, "text/html")}
            response = await client.post(
                f"{GOTENBERG_URL}/forms/chromium/convert/html",
                files=files
            )
            response.raise_for_status()

            # Save test PDF
            output_path = Path("test_output/html_test.pdf")
            output_path.parent.mkdir(exist_ok=True)
            output_path.write_bytes(response.content)

            print(f"✓ Successfully converted HTML to PDF: {output_path}")
            print(f"  PDF size: {len(response.content)} bytes")
            return True
    except Exception as e:
        print(f"✗ HTML conversion failed: {e}")
        return False


async def test_markdown_conversion():
    """Test Markdown to PDF conversion"""
    print("\nTesting Markdown to PDF conversion...")
    try:
        markdown_content = """# Test Markdown Document

This is a **test** document with some *formatting*.

## Features
- Bullet points
- **Bold text**
- *Italic text*

## Code Example
```python
def hello():
    print("Hello, World!")
```
"""

        # Create the HTML template that references the markdown
        html_template = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>Markdown Test</title>
  </head>
  <body>
    {{ toHTML "content.md" }}
  </body>
</html>"""

        async with httpx.AsyncClient(timeout=30.0) as client:
            files = {
                "index.html": ("index.html", html_template, "text/html"),
                "content.md": ("content.md", markdown_content, "text/markdown")
            }
            response = await client.post(
                f"{GOTENBERG_URL}/forms/chromium/convert/markdown",
                files=files
            )
            response.raise_for_status()

            # Save test PDF
            output_path = Path("test_output/markdown_test.pdf")
            output_path.parent.mkdir(exist_ok=True)
            output_path.write_bytes(response.content)

            print(f"✓ Successfully converted Markdown to PDF: {output_path}")
            print(f"  PDF size: {len(response.content)} bytes")
            return True
    except Exception as e:
        print(f"✗ Markdown conversion failed: {e}")
        return False


async def main():
    """Run all tests"""
    print("=" * 60)
    print("Gotenberg MCP Server Tests")
    print("=" * 60)

    results = []

    # Test connection
    results.append(await test_gotenberg_connection())

    if results[0]:  # Only continue if connection works
        results.append(await test_url_conversion())
        results.append(await test_html_conversion())
        results.append(await test_markdown_conversion())

    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"Passed: {passed}/{total}")

    if passed == total:
        print("\n✓ All tests passed! The server is ready to use.")
    else:
        print("\n✗ Some tests failed. Check the output above.")

    return passed == total


if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)
