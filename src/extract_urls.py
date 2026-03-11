"""
extracting URLs / links from Grobid TEI-XML files.
"""

import logging
import re
from pathlib import Path

from lxml import etree

logger = logging.getLogger(__name__)

TEI_NS = "http://www.tei-c.org/ns/1.0"
NSMAP = {"tei": TEI_NS}

# Regex to catch URLs
URL_REGEX = re.compile(
    r"https?://[^\s<>\"')\]},;]+"
)

def extract_urls_from_xml(xml_path: Path) -> list[str]:
    """
    Extract all unique URLs from a TEI-XML file.

    Looks in:
      1. @target attributes on <ptr> and <ref> elements.
      2. via regex.
    """
    tree = etree.parse(str(xml_path))
    urls: set[str] = set()

    # 1. links
    for tag in ("ptr", "ref"):
        for el in tree.iter(f"{{{TEI_NS}}}{tag}"):
            target = el.get("target", "")
            if target.startswith("http"):
                urls.add(target)

    # 2. URLs
    full_text = etree.tostring(tree, method="text", encoding="unicode")
    urls.update(URL_REGEX.findall(full_text))

    return sorted(urls)


def extract_all_urls(xml_dir: Path) -> dict[str, list[str]]:
    """
    Extract URLs from every XML file in xml_dir.

    Returns a dict mapping filename to a list of URLs.
    """
    results: dict[str, list[str]] = {}
    for xml_path in sorted(xml_dir.glob("*.xml")):
        urls = extract_urls_from_xml(xml_path)
        results[xml_path.stem] = urls
        logger.info("%s: %d URLs found", xml_path.name, len(urls))

    return results
