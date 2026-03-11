
"""
Test if GROBID is alive 
"""

import time
import requests
import os
import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format="[%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)

logger = logging.getLogger("wait_for_grobid")

url = os.getenv("GROBID_URL", "http://grobid:8070") + "/api/isalive"

logger.info("Waiting for Grobid...")

while True:
    try:
        r = requests.get(url, timeout=2)
        if r.text.strip() == "true":
            logger.info("Grobid is ready.")
            break
    except requests.exceptions.RequestException:
        pass

    logger.info("Grobid not ready yet, retrying in 3 seconds...")
    time.sleep(3)