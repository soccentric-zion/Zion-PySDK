"""Every module's messages must be usable without any help from the caller.

Each check runs in a new interpreter: the fake server imports some generated
modules itself, which would hide a missing import in the SDK.
"""
from __future__ import annotations

import pkgutil
import subprocess
import sys

import pytest

import zion_sdk.types.modules

MODULE_IDS = sorted(m.name for m in pkgutil.iter_modules(zion_sdk.types.modules.__path__))

_CHECK = """
import importlib, sys
from zion_sdk.peripheral import _build_module_config
from zion_sdk.types._runtime import AnyMessage

module_id = sys.argv[1]
config = _build_module_config(module_id, test_names=["a_test"])
assert config.DESCRIPTOR.full_name == f"hal.modules.{module_id}.Config"
assert list(config.test_names) == ["a_test"]

types = importlib.import_module(f"zion_sdk.types.modules.{module_id}")
sent = AnyMessage(
    type_url=f"type.googleapis.com/hal.modules.{module_id}.Result",
    value=types.Result().to_proto().SerializeToString(),
)
assert isinstance(sent.unpack(), types.Result)
"""


@pytest.mark.parametrize("module_id", MODULE_IDS)
def test_config_and_result_in_a_new_interpreter(module_id: str) -> None:
    proc = subprocess.run(
        [sys.executable, "-c", _CHECK, module_id], capture_output=True, text=True, timeout=60
    )
    assert proc.returncode == 0, proc.stderr


def test_rpu_and_fpga_fabric_are_included() -> None:
    assert {"rpu", "fpga_fabric"} <= set(MODULE_IDS)
