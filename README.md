# Arabic PDF Cleaner

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)

**Clean, deskew, and OCR old scanned Arabic book PDFs into searchable, beautiful outputs.**

Takes scanned Arabic book PDFs — with tilted pages, dirty backgrounds, and no searchable text — and produces clean, deskewed, searchable output in PDF, DOCX, or EPUB format.

---

## Features

- **Automatic deskewing** — detects and corrects page tilt
- **Smart cleaning** — Sauvola binarization, CLAHE contrast enhancement, adaptive denoising
- **Arabic OCR** — Tesseract with Arabic language support (Google Vision planned)
- **Multiple output formats** — PDF, DOCX, EPUB (coming soon)
- **Quality presets** — fast / balanced / best to trade speed for accuracy
- **Fully offline** — no cloud APIs required (cloud OCR available as optional upgrade)
- **Permissive license** — MIT licensed, commercial-friendly from day one

## Architecture

```
                    ┌────────────────────────────────┐
                    │   arabic-pdf-cleaner process    │
                    │   input.pdf -o output.pdf       │
                    └───────────────┬────────────────┘
                                    │
                    ┌───────────────▼────────────────┐
                    │     Pipeline Orchestrator       │
                    │  (config, progress, error mgmt) │
                    └──┬────┬────┬────┬────┬────────┘
                       │    │    │    │    │
          ┌────────────▼┐ ┌▼────▼┐ ┌▼────▼┐ ┌▼──────────┐
          │   Ingest    │ │Deskew│ │Clean │ │    OCR     │
          │ pdf2image   │ │deskew│ │OpenCV│ │ Tesseract  │
          │ pypdf       │ │OpenCV│ │skimg │ │ (or cloud) │
          └─────────────┘ └──────┘ └──────┘ └────────────┘
                                                  │
                                    ┌─────────────▼──────┐
                                    │     Assemble       │
                                    │ pikepdf / docx     │
                                    └────────────────────┘
```

## Quick Start

### Prerequisites

Install system dependencies:

```bash
# macOS
brew install tesseract tesseract-lang poppler

# Ubuntu/Debian
sudo apt install tesseract-ocr tesseract-ocr-ara poppler-utils
```

### Install

```bash
# From source
git clone https://github.com/faisalga/arabic-pdf-cleaner.git
cd arabic-pdf-cleaner
pip install -e .

# With development tools
pip install -e ".[dev]"
```

### Usage

```bash
# Basic — clean and OCR a scanned Arabic PDF
arabic-pdf-cleaner process book.pdf -o book_clean.pdf

# High quality mode for degraded scans
arabic-pdf-cleaner process book.pdf -o book_clean.pdf --quality best

# Process only specific pages
arabic-pdf-cleaner process book.pdf -o chapter1.pdf --pages 1-50

# Output as Word document
arabic-pdf-cleaner process book.pdf -o book.docx --output-format docx

# Verbose output
arabic-pdf-cleaner process book.pdf -o book_clean.pdf -v
```

### CLI Options

```
Usage: arabic-pdf-cleaner process [OPTIONS] INPUT_FILE

Options:
  -o, --output PATH               Output file path (required)
  --engine [tesseract|google-vision]  OCR engine (default: tesseract)
  --quality [fast|balanced|best]   Quality preset (default: balanced)
  -l, --language TEXT              OCR language (default: ara)
  --dpi INTEGER                    Override rendering DPI
  --output-format [pdf|docx|epub]  Output format (default: pdf)
  --pages TEXT                     Page range, e.g. "1-10,15"
  -v, --verbose                    Detailed progress output
  --help                           Show this help
```

## Processing Pipeline

Each page passes through 5 stages:

| Stage | What it does | Library |
|-------|-------------|---------|
| **1. Ingest** | Extract page images from PDF at target DPI | pdf2image, pypdf |
| **2. Deskew** | Detect skew angle, rotate to correct | deskew, OpenCV |
| **3. Clean** | CLAHE → median denoise → Sauvola binarization | OpenCV, scikit-image |
| **4. OCR** | Extract Arabic text from cleaned image | Tesseract (pytesseract) |
| **5. Assemble** | Combine images + text into output file | pikepdf, python-docx |

### Quality Presets

| Preset | DPI | Speed | Use Case |
|--------|-----|-------|----------|
| `fast` | 200 | ~2s/page | Quick previews, already-clean scans |
| `balanced` | 300 | ~5s/page | Most scanned books (recommended) |
| `best` | 400 | ~10s/page | Degraded scans, faded ink, old books |

## Why This Exists

Vast libraries of Arabic books and manuscripts exist only as scanned PDFs. These scans suffer from tilted pages, dirty backgrounds, low contrast, and no searchable text layer. Researchers can't search them, students can't copy quotes, and accessibility tools can't read them.

**No existing open-source tool is specifically optimized for Arabic scanned book cleanup.** This project fills that gap with Arabic-aware preprocessing that preserves the thin strokes, dots, and diacritics critical to Arabic script recognition.

## License Compliance

This project is **MIT licensed** and uses only permissive-licensed dependencies:

| Dependency | License | Purpose |
|-----------|---------|---------|
| OpenCV | Apache 2.0 | Image processing |
| scikit-image | BSD | Sauvola binarization |
| Tesseract | Apache 2.0 | OCR engine |
| pikepdf | MPL 2.0 | PDF assembly |
| pypdf | BSD | PDF reading |
| pdf2image | MIT | PDF rendering |
| Click | BSD | CLI framework |
| Rich | MIT | Terminal UI |

**Notably absent:**
- ❌ **PyMuPDF** (AGPL) — replaced by pdf2image + pikepdf
- ❌ **Surya** in core (GPL) — can be used as an optional plugin

## Development

```bash
# Clone and install
git clone https://github.com/faisalga/arabic-pdf-cleaner.git
cd arabic-pdf-cleaner
pip install -e ".[dev]"

# Run tests
pytest

# Run with coverage
pytest --cov=arabic_pdf_cleaner

# Lint
ruff check src/ tests/

# Type check
mypy src/
```

## Roadmap

- [x] **v0.1** — CLI skeleton, 5-stage pipeline, Tesseract OCR
- [ ] **v0.2** — Invisible text layer in PDF output (proper searchable PDF)
- [ ] **v0.3** — Batch processing (folder of PDFs), image input support
- [ ] **v1.0** — Parallel processing, EPUB output, config files
- [ ] **v1.1** — Google Cloud Vision engine, per-page confidence scores
- [ ] **v1.5** — Web UI (Streamlit/Gradio), Surya OCR plugin
- [ ] **v2.0** — Fine-tuned Arabic OCR models, human-in-the-loop correction

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Python 3.10+ with type hints
- Format with `ruff`
- Tests for new features (pytest)
- **No AGPL or GPL dependencies in core** — permissive licenses only

## Acknowledgments

- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) — the backbone of offline Arabic OCR
- [OpenCV](https://opencv.org/) — image processing workhorse
- [scikit-image](https://scikit-image.org/) — Sauvola binarization
- [pikepdf](https://github.com/pikepdf/pikepdf) — PDF manipulation without AGPL

---

**Made with ☕ for the Arabic-speaking world.**
