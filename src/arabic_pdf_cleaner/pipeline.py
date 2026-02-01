"""Pipeline orchestrator — runs all stages sequentially with progress reporting."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from rich.console import Console
from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    SpinnerColumn,
    TextColumn,
    TimeElapsedColumn,
)

from arabic_pdf_cleaner.config import ProcessingConfig, parse_page_range
from arabic_pdf_cleaner.engines import get_engine
from arabic_pdf_cleaner.stages.assemble import assemble
from arabic_pdf_cleaner.stages.clean import clean_image
from arabic_pdf_cleaner.stages.deskew import deskew_image
from arabic_pdf_cleaner.stages.ingest import ingest_pdf
from arabic_pdf_cleaner.stages.ocr import run_ocr

console = Console()


@dataclass
class PageResult:
    """Result of processing a single page."""

    page_index: int
    skew_angle: float = 0.0
    ocr_text: str = ""
    ocr_confidence: float = 0.0
    error: str | None = None


@dataclass
class ProcessingResult:
    """Result of a full pipeline run."""

    pages_processed: int = 0
    page_results: list[PageResult] = field(default_factory=list)
    skipped_pages: list[int] = field(default_factory=list)
    output_path: Path | None = None


def process(config: ProcessingConfig) -> ProcessingResult:
    """Run the full processing pipeline.

    Stages:
        1. Ingest — PDF → list of page images (numpy arrays)
        2. Deskew — detect and correct page tilt
        3. Clean  — binarize, denoise, enhance
        4. OCR    — extract text from cleaned images
        5. Assemble — combine images + text into output file

    Args:
        config: Full processing configuration.

    Returns:
        ProcessingResult with per-page details.
    """
    result = ProcessingResult()

    if not config.input_path.exists():
        raise FileNotFoundError(f"Input file not found: {config.input_path}")

    # ── Stage 1: Ingest ──────────────────────────────────────────────
    console.print("[bold blue]Stage 1/5:[/bold blue] Ingesting PDF…")
    page_images = ingest_pdf(config.input_path, dpi=config.effective_dpi)
    total_pages = len(page_images)
    console.print(f"  Extracted {total_pages} pages at {config.effective_dpi} DPI")

    # Resolve page range
    if config.pages:
        config.page_indices = parse_page_range(config.pages, total_pages)
        console.print(f"  Processing pages: {config.pages} ({len(config.page_indices)} pages)")
    else:
        config.page_indices = list(range(total_pages))

    # Initialize OCR engine
    engine = get_engine(config.engine, language=config.language)

    # ── Stages 2–4: Per-page processing ──────────────────────────────
    cleaned_images: list[np.ndarray] = []
    ocr_texts: list[str] = []

    progress = Progress(
        SpinnerColumn(),
        TextColumn("[bold blue]{task.description}"),
        BarColumn(),
        MofNCompleteColumn(),
        TimeElapsedColumn(),
        console=console,
    )

    with progress:
        task = progress.add_task(
            "Processing pages…",
            total=len(config.page_indices),
        )

        for idx in config.page_indices:
            page_result = PageResult(page_index=idx)
            image = page_images[idx]

            try:
                # Stage 2: Deskew
                deskewed, angle = deskew_image(
                    image,
                    skip_threshold=config.quality_params["skip_deskew_threshold"],
                )
                page_result.skew_angle = angle

                # Stage 3: Clean
                cleaned = clean_image(
                    deskewed,
                    denoise_strength=config.quality_params["denoise_strength"],
                    sauvola_window=config.quality_params["sauvola_window"],
                )

                # Stage 4: OCR
                ocr_result = run_ocr(engine, cleaned)
                page_result.ocr_text = ocr_result.text
                page_result.ocr_confidence = ocr_result.confidence

                cleaned_images.append(cleaned)
                ocr_texts.append(ocr_result.text)

            except Exception as exc:
                page_result.error = str(exc)
                result.skipped_pages.append(idx)
                # Use original image as fallback so assembly doesn't break
                cleaned_images.append(image)
                ocr_texts.append("")
                if config.verbose:
                    console.print(f"  [yellow]⚠ Page {idx + 1}: {exc}[/yellow]")

            result.page_results.append(page_result)
            progress.advance(task)

    # ── Stage 5: Assemble ────────────────────────────────────────────
    console.print(f"[bold blue]Stage 5/5:[/bold blue] Assembling {config.output_format.value}…")
    assemble(
        images=cleaned_images,
        texts=ocr_texts,
        output_path=config.output_path,
        output_format=config.output_format,
    )

    result.pages_processed = len(config.page_indices) - len(result.skipped_pages)
    result.output_path = config.output_path

    return result
