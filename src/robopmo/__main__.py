"""Module entrypoint to allow `python -m robopmo`."""

from .cli import main


if __name__ == "__main__":
    raise SystemExit(main())
