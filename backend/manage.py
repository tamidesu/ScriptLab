#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys


def main():
    """Run administrative tasks."""
    # Add the coachroom package directory to sys.path so that
    # 'config', 'core', 'coaching', and 'ai' modules resolve correctly.
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    SCRIPT_LAB_DIR = os.path.join(BASE_DIR, "scriptlab")
    if SCRIPT_LAB_DIR not in sys.path:
        sys.path.insert(0, SCRIPT_LAB_DIR)

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
