"""Dependency bootstrap command."""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path


PYTHON_DEPENDENCIES = [
    ("requests", "requests"),
    ("openai", "openai"),
    ("anthropic", "anthropic"),
]


def register(subparsers) -> None:
    parser = subparsers.add_parser(
        "setup",
        help="Install required Python and Node dependencies for ROBOPMO",
    )
    parser.add_argument(
        "--skip-npm",
        action="store_true",
        help="Skip npm install even if package.json is present",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Report missing dependencies without installing them",
    )
    parser.set_defaults(handler=_run)


def _ensure_python_packages(*, dry_run: bool) -> bool:
    missing = [pip_name for module_name, pip_name in PYTHON_DEPENDENCIES if importlib.util.find_spec(module_name) is None]
    if not missing:
        print("Python dependencies already satisfied.")
        return True

    print(f"Missing Python packages: {', '.join(missing)}")
    if dry_run:
        return False

    cmd = [sys.executable, "-m", "pip", "install", *missing]
    print("Running:", " ".join(cmd))
    result = subprocess.run(cmd, check=False)
    if result.returncode != 0:
        print("pip install failed; see output above.")
        return False

    print("Python packages installed.")
    return True


def _ensure_npm_dependencies(repo_root: Path, *, dry_run: bool, skip: bool) -> bool:
    package_json = repo_root / "package.json"
    if skip or not package_json.exists():
        if package_json.exists():
            print("Skipping npm install (requested).")
        else:
            print("No package.json detected; skipping npm step.")
        return True

    npm_exe = shutil.which("npm")
    if npm_exe is None:
        print("npm not found in PATH; install Node.js to enable agent SDK tooling.")
        return False

    if dry_run:
        print("npm install would run in dry-run mode.")
        return True

    cmd = [npm_exe, "install"]
    print("Running:", " ".join(cmd))
    result = subprocess.run(cmd, cwd=str(repo_root), check=False)
    if result.returncode != 0:
        print("npm install failed; see output above.")
        return False

    print("Node dependencies installed.")
    return True


def _check_graphviz() -> None:
    if shutil.which("dot"):
        print("Graphviz detected (dot).")
    else:
        print("Graphviz 'dot' executable not found; install it for PNG visualizations (e.g., `brew install graphviz`).")


def _run(args) -> int:
    repo_root = Path(__file__).resolve().parents[3]

    python_ok = _ensure_python_packages(dry_run=args.dry_run)
    npm_ok = _ensure_npm_dependencies(repo_root, dry_run=args.dry_run, skip=args.skip_npm)
    _check_graphviz()

    return 0 if python_ok and npm_ok else 1
