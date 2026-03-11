#!/usr/bin/env python3
"""
Running file for pipeline

python run_pipeline.py                        # uses the config file from /config.yaml
python run_pipeline.py --config path/to/cfg   # custom config file
"""

import argparse
import logging
import sys
from pathlib import Path

from src.pipeline import run


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analyze papers using Grobid."
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config/config.yaml"),
        help="Path to the YAML configuration file (default: config/config.yaml)",
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="[%(levelname)s] %(name)s: %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )

    project_root = Path(__file__).resolve().parent
    run(args.config, project_root)


if __name__ == "__main__":
    main()
