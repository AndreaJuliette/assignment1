"""
pipeline that runs all the steps.
"""

import json
import logging
import os
from pathlib import Path

import pandas as pd
import yaml

from src.parse_pdfs import parse_all_pdfs
from src.extract_abstracts import extract_all_abstracts
from src.keyword_cloud import generate_keyword_cloud
from src.count_figures import count_all_figures, plot_figure_counts
from src.extract_urls import extract_all_urls

logger = logging.getLogger(__name__)


def load_config(config_path: Path) -> dict:
    """Load the configuration file."""
    with open(config_path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def run(config_path: Path, project_root: Path | None = None) -> None:
    """Execute the all the steps of our pipeline."""
    cfg = load_config(config_path)

    root = project_root or config_path.parent.parent
    input_dir = root / cfg["paths"]["input_dir"]
    output_dir = root / cfg["paths"]["output_dir"]
    figures_dir = root / cfg["paths"]["figures_dir"]

    output_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    grobid_url = os.environ.get("GROBID_URL", cfg["grobid"]["server_url"])
    grobid_timeout = cfg["grobid"]["timeout"]

    # Step 1. Parse PDFs with Grobid
    
    logger.info("STEP 1: Parsing PDFs with Grobid")

    xml_paths = parse_all_pdfs(input_dir, output_dir, grobid_url, grobid_timeout)

    if not xml_paths:
        logger.error("No XML files were produced. Ending pipeline.")
        return
    
    # Step 2. Extract abstracts

    logger.info("STEP 2: Extracting abstracts")

    abstracts = extract_all_abstracts(output_dir)

    abstracts_out = output_dir / "abstracts.json"
    with open(abstracts_out, "w", encoding="utf-8") as f:
        json.dump(abstracts, f, indent=2, ensure_ascii=False)

    logger.info("Abstracts saved to %s", abstracts_out)

    # Step 3. Generate keyword cloud

    logger.info("STEP 3: Generating keyword cloud")

    wc_cfg = cfg["wordcloud"]
    generate_keyword_cloud(
        abstracts,
        output_path=figures_dir / "keyword_cloud.png",
        width=wc_cfg["width"],
        height=wc_cfg["height"],
        max_words=wc_cfg["max_words"],
        background_color=wc_cfg["background_color"],
        colormap=wc_cfg["colormap"],
    )

    # Step 4. Count figures and visualize

    logger.info("STEP 4: Counting figures per article")

    fig_df = count_all_figures(output_dir)

    fig_csv = output_dir / "figure_counts.csv"
    fig_df.to_csv(fig_csv, index=False)
    logger.info("Figure counts saved to %s", fig_csv)

    plot_cfg = cfg["plots"]
    plot_figure_counts(
        fig_df,
        output_path=figures_dir / "figure_counts.png",
        bar_color=plot_cfg["figure_count_color"],
        dpi=plot_cfg["dpi"],
    )

    # Step 5. Extract URLs

    logger.info("STEP 5: Extracting URLs from papers")

    urls = extract_all_urls(output_dir)

    urls_out = output_dir / "urls.json"
    with open(urls_out, "w", encoding="utf-8") as f:
        json.dump(urls, f, indent=2, ensure_ascii=False)
    logger.info("URLs saved to %s", urls_out)

    # Summary

    total_urls = sum(len(v) for v in urls.values())

    logger.info("PIPELINE COMPLETE")
    logger.info("  Papers parsed  : %d", len(xml_paths))
    logger.info("  Abstracts      : %d", len(abstracts))
    logger.info("  Total figures  : %d", fig_df["figure_count"].sum())
    logger.info("  Total URLs     : %d", total_urls)
    logger.info("  Results in     : %s", output_dir)
    logger.info("  Figures in     : %s", figures_dir)
