# Usage Guide

## Installation

### Prerequisites

**System dependencies** (must be installed separately):

```bash
# macOS
brew install tesseract tesseract-lang poppler

# Ubuntu/Debian
sudo apt install tesseract-ocr tesseract-ocr-ara poppler-utils

# Fedora
sudo dnf install tesseract tesseract-langpack-ara poppler-utils
```

**Python package:**

```bash
# From PyPI (when published)
pip install arabic-pdf-cleaner

# From source (development)
git clone https://github.com/faisalga/arabic-pdf-cleaner.git
cd arabic-pdf-cleaner
pip install -e ".[dev]"
```

## Quick Start

```bash
# Basic usage — process a scanned PDF
arabic-pdf-cleaner process input.pdf -o output.pdf

# High quality processing
arabic-pdf-cleaner process input.pdf -o output.pdf --quality best

# Process specific pages
arabic-pdf-cleaner process input.pdf -o output.pdf --pages 1-50

# Output as DOCX
arabic-pdf-cleaner process input.pdf -o output.docx --output-format docx

# Verbose output with progress details
arabic-pdf-cleaner process input.pdf -o output.pdf -v
```

## CLI Reference

### `arabic-pdf-cleaner process`

Process a scanned Arabic PDF through the cleaning pipeline.

```
Usage: arabic-pdf-cleaner process [OPTIONS] INPUT_FILE

Options:
  -o, --output PATH            Output file path (required)
  --engine [tesseract|google-vision]
                               OCR engine to use (default: tesseract)
  --quality [fast|balanced|best]
                               Processing quality preset (default: balanced)
  -l, --language TEXT          OCR language code (default: ara)
  --dpi INTEGER                Override DPI for rendering
  --output-format [pdf|docx|epub]
                               Output format (default: pdf)
  --pages TEXT                 Page range, e.g. "1-10,15,20-30"
  -v, --verbose                Show detailed progress
  --help                       Show help and exit
```

### Quality Presets

| Preset | DPI | Speed | Best For |
|--------|-----|-------|----------|
| `fast` | 200 | ~2s/page | Quick preview, clean scans |
| `balanced` | 300 | ~5s/page | Most scanned books (default) |
| `best` | 400 | ~10s/page | Degraded scans, faded ink |

### Processing Pipeline

Each page goes through 5 stages:

1. **Ingest** — Extract page images from PDF at the configured DPI
2. **Deskew** — Detect and correct page tilt using projection profile method
3. **Clean** — CLAHE contrast enhancement → median denoise → Sauvola binarization
4. **OCR** — Extract Arabic text using the selected engine
5. **Assemble** — Combine cleaned images + OCR text into the output file

### Page Ranges

Use `--pages` to process a subset of the document:

```bash
--pages 1-10        # Pages 1 through 10
--pages 5           # Only page 5
--pages 1-3,7,10-15 # Multiple ranges
```

Page numbers are 1-indexed (first page is 1, not 0).

## OCR Engines

### Tesseract (default)

Free, offline, good baseline accuracy for Arabic text.

```bash
arabic-pdf-cleaner process book.pdf -o clean.pdf --engine tesseract
```

For best results, install the `tessdata_best` Arabic model:

```bash
# macOS (via Homebrew)
brew install tesseract-lang  # Includes all languages including Arabic

# Manual (any platform)
# Download ara.traineddata from:
# https://github.com/tesseract-ocr/tessdata_best/raw/main/ara.traineddata
# Place in your tessdata directory (usually /usr/share/tesseract-ocr/5/tessdata/)
```

### Google Cloud Vision (planned)

Highest accuracy (~95%) but requires a Google Cloud account. Coming in v1.1.

```bash
# Install cloud dependencies
pip install arabic-pdf-cleaner[cloud]

# Will be available as:
arabic-pdf-cleaner process book.pdf -o clean.pdf --engine google-vision
```

## Tips for Best Results

1. **Use `--quality best` for degraded scans** — old books with yellowed pages,
   faded ink, or heavy noise benefit from higher DPI and more aggressive cleaning.

2. **Check page orientation** — if pages are rotated 90° or 180°, deskew won't
   fix that. Rotate them manually first using any PDF viewer.

3. **Process in batches** — for very large books (500+ pages), process in chunks
   using `--pages` to manage memory usage.

4. **Bilingual documents** — use `--language ara+eng` for documents with mixed
   Arabic and English text.

## Troubleshooting

### "Tesseract not found"

Make sure Tesseract is installed and in your PATH:

```bash
tesseract --version  # Should print version 5.x
```

### "Language pack not found"

Install the Arabic language pack:

```bash
tesseract --list-langs  # Should include 'ara'
```

### "Poppler not installed"

pdf2image requires Poppler for PDF rendering:

```bash
# macOS
brew install poppler

# Ubuntu
sudo apt install poppler-utils
```

### Poor OCR accuracy

- Try `--quality best` for more aggressive preprocessing
- Ensure you have `tessdata_best` models (not the default `tessdata_fast`)
- Check if the scan is very low resolution — 300 DPI is the minimum for good OCR
