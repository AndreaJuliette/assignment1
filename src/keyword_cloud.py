"""
generating a keyword cloud from abstract texts.
"""

import logging
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from wordcloud import WordCloud

logger = logging.getLogger(__name__)


def generate_keyword_cloud(
    abstracts: dict[str, str],
    output_path: Path,
    width: int = 1200,
    height: int = 600,
    max_words: int = 100,
    background_color: str = "white",
    colormap: str = "viridis",
) -> Path:
    """
    Create a word cloud image from a collection of abstracts.

    Returns the path to the saved image.
    """
    combined_text = " ".join(abstracts.values())

    if not combined_text.strip():
        logger.warning("No text available for word cloud generation")
        return output_path

    wc = WordCloud(
        width=width,
        height=height,
        max_words=max_words,
        background_color=background_color,
        colormap=colormap,
    ).generate(combined_text)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(width / 100, height / 100))
    ax.imshow(wc, interpolation="bilinear")
    ax.axis("off")
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)

    logger.info("Word cloud saved to %s", output_path)
    return output_path
