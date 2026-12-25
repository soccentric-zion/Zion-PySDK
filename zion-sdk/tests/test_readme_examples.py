"""The code shown in the READMEs must at least be valid Python."""
from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

SDK_ROOT = Path(__file__).resolve().parent.parent
BLOCKS = [
    pytest.param(match, id=f"{readme.parent.name}-{number}")
    for readme in (SDK_ROOT / "README.md", SDK_ROOT / "examples" / "README.md")
    for number, match in enumerate(
        re.findall(r"^```python[ \t]*\n(.*?)^```", readme.read_text(), re.M | re.S)
    )
]


def test_readmes_have_python_examples() -> None:
    assert len(BLOCKS) >= 2


@pytest.mark.parametrize("code", BLOCKS)
def test_example_parses(code: str) -> None:
    ast.parse(code)
