"""Allow ``python -m specfirst_qa`` as an alternative to the CLI script."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
