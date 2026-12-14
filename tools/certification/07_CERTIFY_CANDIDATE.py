"""Explicit certify entry point; common campaign policy and evidence contracts."""
import sys
from campaign import main

if __name__ == "__main__":
    sys.exit(main(["--phase", "certify", *sys.argv[1:]]))
