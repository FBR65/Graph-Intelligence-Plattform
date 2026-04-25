"""Einstiegspunkt für die Graph-Intelligence-Plattform."""
from __future__ import annotations

import logging
import sys

from app.ui.main_page import start

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)

if __name__ == "__main__":
    start()
