#!/usr/bin/env python3
"""Backward-compatible entry point for the canonical schema validator/exporter."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ontology_bridge.schema import validate, export, literal, iri, exact_keys, main

if __name__ == '__main__':
    raise SystemExit(main())
