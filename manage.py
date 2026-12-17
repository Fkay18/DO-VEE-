#!/usr/bin/env python
"""Run Django commands from the repository root."""

import os
import sys
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Django is not installed in the active Python environment."
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
