"""Manual dummy data generation helper script."""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"

sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(SRC_ROOT))

from dummy_data.cli import main  # noqa: E402


def _normalize_args(raw_args: list[str]) -> list[str]:
    providers = {"manual", "openai", "agent"}
    if not raw_args or raw_args[0].startswith("-"):
        return ["manual", *raw_args]
    if raw_args[0] not in providers:
        return ["manual", *raw_args]
    return raw_args


if __name__ == "__main__":
    args = _normalize_args(sys.argv[1:])
    raise SystemExit(main(args))
