#!/usr/bin/env python3
"""Wrapper script delegating to ``doss_workflows.cli.extract``."""

from doss_workflows.cli.extract import main


if __name__ == "__main__":
    raise SystemExit(main())