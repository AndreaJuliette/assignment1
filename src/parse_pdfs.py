"""
parsing PDF files using the Grobid service.
"""

import logging
from pathlib import Path

import requests

logger = logging.getLogger(__name__)


def parse_pdf(pdf_path: Path, grobid_url: str, timeout: int = 60) -> str:
    """Parse a PDF with Grobid and return the TEI-XML string."""
    endpoint = f"{grobid_url}/api/processFulltextDocument"

    with open(pdf_path, "rb") as f:
        response = requests.post(
            endpoint,
            files={"input": (pdf_path.name, f, "application/pdf")},
            timeout=timeout,
        )

    response.raise_for_status()
    return response.text


def parse_all_pdfs(input_dir: Path, output_dir: Path, grobid_url: str,
                   timeout: int = 60) -> list[Path]:
    """
    Parse all  PDFs in input_dir* and write TEI-XML files to output_dir*.

    Returns a list of paths to the XML files.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    pdf_files = sorted(input_dir.glob("*.pdf"))

    if not pdf_files:
        logger.warning("No PDF files found in %s", input_dir)
        return []

    xml_paths: list[Path] = []
    for pdf_path in pdf_files:
        logger.info("Parsing %s …", pdf_path.name)
        try:
            tei_xml = parse_pdf(pdf_path, grobid_url, timeout)
            xml_out = output_dir / pdf_path.with_suffix(".xml").name
            xml_out.write_text(tei_xml, encoding="utf-8")
            xml_paths.append(xml_out)
            logger.info("  -> %s", xml_out.name)
        except requests.RequestException as exc:
            logger.error("Failed to parse %s: %s", pdf_path.name, exc)

    return xml_paths
