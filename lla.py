#!/usr/bin/env python3
"""Ponto de entrada compatível para execução direta do clone (python lla.py ...)."""
import sys

from lla.cli import main

if __name__ == "__main__":
    sys.exit(main())
