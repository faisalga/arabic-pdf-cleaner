"""Command-line interface for Arabic PDF Cleaner."""

from __future__ import annotations

from pathlib import Path

import click
from rich.console import Console

from arabic_pdf_cleaner import __version__
from arabic_pdf_cleaner.config import (
    OCREngine,
    OutputFormat,
    ProcessingConfig,
    QualityPreset,
)
from arabic_pdf_cleaner.pipeline import process

console = Console()


@click.group(invoke_without_command=True)
@click.version_option(version=__version__, prog_name="arabic-pdf-cleaner")
@click.pass_context
def main(ctx: click.Context) -> None:
    """Arabic PDF Cleaner — clean, deskew, and OCR scanned Arabic book PDFs.

    Takes old, scanned Arabic book PDFs with tilted pages, dirty backgrounds,
    and no searchable text — and produces clean, deskewed, searchable output.

    \b
    Quick start:
        arabic-pdf-cleaner process input.pdf -o output.pdf
        arabic-pdf-cleaner process input.pdf -o output.docx --output-format docx
        arabic-pdf-cleaner process input.pdf -o clean.pdf --quality best --engine tesseract
    """
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


@main.command()
@click.argument("input_file", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option(
    "-o",
    "--output",
    "output_file",
    required=True,
    type=click.Path(dir_okay=False, path_type=Path),
    help="Output file path.",
)
@click.option(
    "--engine",
    type=click.Choice(["tesseract", "google-vision"], case_sensitive=False),
    default="tesseract",
    show_default=True,
    help="OCR engine to use.",
)
@click.option(
    "--quality",
    type=click.Choice(["fast", "balanced", "best"], case_sensitive=False),
    default="balanced",
    show_default=True,
    help="Processing quality preset (affects DPI, denoising, binarization).",
)
@click.option(
    "--language",
    "-l",
    default="ara",
    show_default=True,
    help="OCR language code (Tesseract language pack name).",
)
@click.option(
    "--dpi",
    type=int,
    default=None,
    help="Override DPI for page rendering (default: set by quality preset).",
)
@click.option(
    "--output-format",
    "output_format",
    type=click.Choice(["pdf", "docx", "epub"], case_sensitive=False),
    default="pdf",
    show_default=True,
    help="Output file format.",
)
@click.option(
    "--pages",
    default=None,
    help='Page range to process, e.g. "1-10,15,20-30" (default: all pages).',
)
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    default=False,
    help="Enable verbose output with detailed progress.",
)
def process_cmd(
    input_file: Path,
    output_file: Path,
    engine: str,
    quality: str,
    language: str,
    dpi: int | None,
    output_format: str,
    pages: str | None,
    verbose: bool,
) -> None:
    """Process a scanned Arabic PDF through the cleaning pipeline.

    Runs the full pipeline: Ingest → Deskew → Clean → OCR → Assemble.

    \b
    Examples:
        arabic-pdf-cleaner process book.pdf -o book_clean.pdf
        arabic-pdf-cleaner process book.pdf -o book_clean.pdf --quality best
        arabic-pdf-cleaner process book.pdf -o chapter1.pdf --pages 1-50
        arabic-pdf-cleaner process book.pdf -o book.docx --output-format docx
    """
    config = ProcessingConfig(
        input_path=input_file,
        output_path=output_file,
        output_format=OutputFormat(output_format),
        quality=QualityPreset(quality),
        dpi=dpi,
        language=language,
        pages=pages,
        engine=OCREngine(engine),
        verbose=verbose,
    )

    if verbose:
        console.print(f"[dim]Input:   {config.input_path}[/dim]")
        console.print(f"[dim]Output:  {config.output_path}[/dim]")
        console.print(f"[dim]Engine:  {config.engine.value}[/dim]")
        console.print(f"[dim]Quality: {config.quality.value} ({config.effective_dpi} DPI)[/dim]")
        console.print(f"[dim]Language: {config.language}[/dim]")
        console.print(f"[dim]Format:  {config.output_format.value}[/dim]")
        console.print()

    try:
        result = process(config)
    except FileNotFoundError as exc:
        console.print(f"[red bold]Error:[/red bold] {exc}")
        raise SystemExit(1) from exc
    except Exception as exc:
        console.print(f"[red bold]Pipeline error:[/red bold] {exc}")
        if verbose:
            console.print_exception()
        raise SystemExit(1) from exc

    # Summary
    console.print()
    console.print(f"[green bold]✓ Done![/green bold] Processed {result.pages_processed} pages.")
    console.print(f"  Output: [cyan]{config.output_path}[/cyan]")

    if result.skipped_pages:
        console.print(
            f"  [yellow]Skipped {len(result.skipped_pages)} pages "
            f"(errors: see verbose output)[/yellow]"
        )
