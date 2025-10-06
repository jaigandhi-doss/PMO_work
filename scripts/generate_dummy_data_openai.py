"""Helper for invoking the OpenAI JSON-based dummy data generator."""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"

sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(SRC_ROOT))

from dummy_data.cli import main  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main(["openai", *sys.argv[1:]]))
