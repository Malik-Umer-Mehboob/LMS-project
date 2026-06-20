#!/usr/bin/env python
"""Standalone seed script — run: python seed.py (from repo root with backend on PYTHONPATH)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django

django.setup()

from django.core.management import call_command

if __name__ == "__main__":
    call_command("seed")
