"""Docstrings, examples and docs must point at the port Zion-Client serves."""
from __future__ import annotations

from pathlib import Path

SDK_ROOT = Path(__file__).resolve().parent.parent


def test_no_text_points_at_the_wrong_port() -> None:
    files = [
        *SDK_ROOT.glob("*.md"),
        *SDK_ROOT.glob("examples/*"),
        *SDK_ROOT.glob("src/zion_sdk/*.py"),
    ]
    assert files
    # HalService listens on 50052; 50051 is the Client's link to the server.
    wrong = [
        str(f.relative_to(SDK_ROOT)) for f in files if f.is_file() and "50051" in f.read_text()
    ]
    assert wrong == []
