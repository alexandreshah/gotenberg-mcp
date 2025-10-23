#!/usr/bin/env python3
"""
Test markdown to PDF conversion
"""

import asyncio
import httpx
from pathlib import Path

GOTENBERG_URL = "http://localhost:3333"


async def test_markdown_direct():
    """Test markdown conversion directly with Gotenberg API"""
    print("Testing Markdown to PDF conversion (direct API call)...")
    try:
        markdown_content = """# Hello Markdown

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

        async with httpx.AsyncClient(timeout=30.0) as client:
            files = {"index.html": ("index.html", markdown_content, "text/markdown")}

            response = await client.post(
                f"{GOTENBERG_URL}/forms/chromium/convert/markdown",
                files=files
            )

            print(f"Response status: {response.status_code}")
            print(f"Response headers: {response.headers}")

            if response.status_code != 200:
                print(f"Response body: {response.text}")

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
        import traceback
        traceback.print_exc()
        return False


async def test_markdown_with_wrapper():
    """Test markdown conversion using our wrapper function"""
    print("\nTesting Markdown to PDF conversion (via wrapper)...")
    try:
        # Import our server code
        import sys
        sys.path.insert(0, '/Users/ashah/work/gotenberg-mcp')
        from server import convert_markdown_to_pdf, ConvertMarkdownParams

        markdown_content = """# Test Document

This is a test of the markdown conversion wrapper.

## Section 1
Some content here.
"""

        params = ConvertMarkdownParams(
            markdown_content=markdown_content,
            output_path="test_output/markdown_wrapper_test.pdf"
        )

        result = await convert_markdown_to_pdf(params)
        print(f"✓ {result}")
        return True

    except Exception as e:
        print(f"✗ Wrapper test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    print("=" * 60)
    print("Markdown to PDF Conversion Tests")
    print("=" * 60)

    results = []
    results.append(await test_markdown_direct())
    results.append(await test_markdown_with_wrapper())

    print("\n" + "=" * 60)
    print(f"Passed: {sum(results)}/{len(results)}")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
