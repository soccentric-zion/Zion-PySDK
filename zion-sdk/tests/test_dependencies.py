"""The declared minimum versions must be able to import the generated code."""
from __future__ import annotations

import re
from pathlib import Path

SDK_ROOT = Path(__file__).resolve().parent.parent
PROTO = SDK_ROOT / "src" / "zion_sdk" / "_proto"


def _version(text: str) -> tuple[int, ...]:
    return tuple(int(part) for part in text.split("."))


def _minimum(package: str) -> tuple[int, ...]:
    pyproject = (SDK_ROOT / "pyproject.toml").read_text()
    match = re.search(rf'^\s*"{package}>=([0-9.]+)', pyproject, re.MULTILINE)
    assert match, f"{package} has no minimum version"
    return _version(match.group(1))


def test_grpcio_minimum_covers_the_generated_stubs() -> None:
    needed = max(
        _version(v)
        for f in PROTO.rglob("*_pb2_grpc.py")
        for v in re.findall(r"^GRPC_GENERATED_VERSION = '([0-9.]+)'", f.read_text(), re.M)
    )
    assert _minimum("grpcio") >= needed


def test_protobuf_minimum_covers_the_generated_messages() -> None:
    needed = max(
        _version(".".join(found))
        for f in PROTO.rglob("*_pb2.py")
        for found in re.findall(r"^# Protobuf Python Version: (\d+)\.(\d+)\.(\d+)", f.read_text(), re.M)
    )
    assert _minimum("protobuf") >= needed
