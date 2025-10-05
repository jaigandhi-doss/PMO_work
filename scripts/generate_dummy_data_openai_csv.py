"""Entrypoint for the OpenAI CSV dummy data generator."""

import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from openai_dummy_data_generator.csv_cli import main  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main())
