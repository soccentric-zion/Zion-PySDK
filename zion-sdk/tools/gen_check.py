#!/usr/bin/env python3
"""Fail when the committed bindings differ from what the HAL protos produce.

Generation runs on a temporary copy of the SDK, so the working tree is only read.

Run from the SDK repo root:

    python tools/gen_check.py
"""
from __future__ import annotations

import filecmp
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SDK_ROOT = Path(__file__).resolve().parent.parent
PROTOS = SDK_ROOT.parent.parent / "Zion-HAL" / "protos"
GENERATED = [Path("src/zion_sdk/_proto"), Path("src/zion_sdk/types")]


def differences(committed: Path, fresh: Path) -> list[str]:
    """Return the relative paths that are missing from or differ between the trees."""
    names = {
        p.relative_to(root)
        for root in (committed, fresh)
        for p in root.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }
    return sorted(
        str(name)
        for name in names
        if not (committed / name).is_file()
        or not (fresh / name).is_file()
        or not filecmp.cmp(committed / name, fresh / name, shallow=False)
    )


def main() -> int:
    if not PROTOS.is_dir():
        print(f"gen-check SKIPPED: {PROTOS} not found (clone Zion-HAL next to this repo).")
        return 0

    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp)
        ignore = shutil.ignore_patterns("__pycache__")
        for part in ("tools", "src"):
            shutil.copytree(SDK_ROOT / part, copy / part, ignore=ignore)
        for command in (
            [str(copy / "tools" / "gen_proto.py"), "--protos", str(PROTOS)],
            [str(copy / "tools" / "gen_types.py")],
        ):
            proc = subprocess.run(
                [sys.executable, *command], capture_output=True, text=True, check=False
            )
            if proc.returncode != 0:
                print(proc.stdout + proc.stderr, file=sys.stderr)
                return proc.returncode
        stale = [
            f"{directory / name}"
            for directory in GENERATED
            for name in differences(SDK_ROOT / directory, copy / directory)
        ]

    if stale:
        print("gen-check FAILED: stubs are stale; run 'make gen' and commit.")
        print("\n".join(f"  {path}" for path in stale))
        return 1
    print("gen-check passed: stubs are up-to-date.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
