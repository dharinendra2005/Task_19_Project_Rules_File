"""Entry point for running `python -m secure_note`."""

import sys

from secure_note.cli import main

if __name__ == "__main__":
    sys.exit(main())
