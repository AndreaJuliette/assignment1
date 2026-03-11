"""
extracting abstracts from Grobid TEI-XML files.
"""

import logging
from pathlib import Path

from lxml import etree

logger = logging.getLogger(__name__)

TEI_NS = "http://www.tei-c.org/ns/1.0"
NSMAP = {"tei": TEI_NS}


def extract_abstract(xml_path: Path) -> str | None:
    """Return the abstract text from a TEI-XML file, or None if does not exists."""
    tree = etree.parse(str(xml_path))
    abstract_el = tree.find(".//tei:profileDesc/tei:abstract", namespaces=NSMAP)

    if abstract_el is None:
        logger.warning("No abstract in %s", xml_path.name)
        return None

    text = " ".join(abstract_el.itertext()).strip()
    return text if text else None


def extract_all_abstracts(xml_dir: Path) -> dict[str, str]:
    """
    Extract abstracts from every XML file in xml_dir.

    Returns a dict mapping filename to abstract text.
    """
    abstracts: dict[str, str] = {}
    for xml_path in sorted(xml_dir.glob("*.xml")):
        abstract = extract_abstract(xml_path)
        if abstract:
            abstracts[xml_path.stem] = abstract
            logger.info("Extracted abstract from %s",
                        xml_path.name)
    return abstracts
