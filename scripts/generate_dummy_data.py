"""Entry point for generating dummy data using the dummy_data_generator package."""

import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from dummy_data_generator.cli import main  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main())
