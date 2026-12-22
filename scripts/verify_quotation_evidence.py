"""Offline quotation snapshot verification using only the Python standard library."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from nexus.quotation_verifier import main

if __name__ == '__main__':
    sys.exit(main())
