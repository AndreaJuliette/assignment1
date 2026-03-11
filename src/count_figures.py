"""
counting figures per article from Grobid TEI-XML files
and producing a bar-chart.
"""

import logging
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from lxml import etree

logger = logging.getLogger(__name__)

TEI_NS = "http://www.tei-c.org/ns/1.0"
NSMAP = {"tei": TEI_NS}


def count_figures_in_xml(xml_path: Path) -> int:
    """Return the number of figure elements in a TEI-XML file."""
    tree = etree.parse(str(xml_path))
    figures = tree.findall(".//tei:figure", namespaces=NSMAP)
    return len(figures)


def count_all_figures(xml_dir: Path) -> pd.DataFrame:
    """
    Count figures for every XML file in xml_dir.

    Returns a DataFrame with columns paper' and figure_count.
    """
    records: list[dict] = []
    for xml_path in sorted(xml_dir.glob("*.xml")):
        count = count_figures_in_xml(xml_path)
        records.append({"paper": xml_path.stem, "figure_count": count})
        logger.info("%s: %d figures", xml_path.name, count)

    return pd.DataFrame(records)


def plot_figure_counts(
    df: pd.DataFrame,
    output_path: Path,
    bar_color: str = "#2196F3",
    dpi: int = 150,
) -> Path:
    """
    Create a horizontal bar chart of figure per paper.

    Returns the path of image.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(10, max(4, len(df) * 0.6)))
    ax.barh(df["paper"], df["figure_count"], color=bar_color)
    ax.set_xlabel("Number of Figures")
    ax.set_title("Figures per Article")
    ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig(output_path, dpi=dpi)
    plt.close(fig)

    logger.info("Figure count chart saved to %s", output_path)
    return output_path
