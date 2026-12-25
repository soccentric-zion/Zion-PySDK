"""A single-shot run returns every test, and the SDK decodes all of them."""
from __future__ import annotations

import importlib
import pkgutil

import pytest

from zion_sdk import _convert
from zion_sdk._proto import common_pb2
from zion_sdk.types import common as common_types
from zion_sdk.types import modules as module_types


def _returns_results(module_id: str) -> bool:
    # Modules without test code have another ``Result`` shape and no results.
    pb = importlib.import_module(f"zion_sdk._proto.modules.{module_id}_pb2")
    return "results" in pb.Result.DESCRIPTOR.fields_by_name


MODULE_IDS = sorted(
    m.name for m in pkgutil.iter_modules(module_types.__path__) if _returns_results(m.name)
)


def _varint(value: int) -> bytes:
    out = bytearray()
    while value > 0x7F:
        out.append(value & 0x7F | 0x80)
        value >>= 7
    out.append(value)
    return bytes(out)


@pytest.mark.parametrize("module_id", MODULE_IDS)
def test_decodes_every_result_of_a_run(module_id: str) -> None:
    # Written like Zion-Client writes it: each test as field 2, without the
    # module's generated code.
    payload = b""
    for name, status in (
        ("first", common_pb2.TEST_STATUS_PASS),
        ("second", common_pb2.TEST_STATUS_FAIL),
        ("third", common_pb2.TEST_STATUS_SKIPPED),
    ):
        test = common_pb2.TestResult(name=name, module_id=module_id)
        test.output.status = status
        test.output.metrics["reading"].double_value = 45.0
        data = test.SerializeToString()
        payload += b"\x12" + _varint(len(data)) + data

    envelope = common_pb2.ResultEnvelope(module_id=module_id)
    envelope.payload.type_url = f"type.googleapis.com/hal.modules.{module_id}.Result"
    envelope.payload.value = payload

    result = _convert.unpack_result(common_types.ResultEnvelope.from_proto(envelope))

    assert [t.name for t in result.results] == ["first", "second", "third"]
    assert [t.output.status for t in result.results] == [
        common_pb2.TEST_STATUS_PASS,
        common_pb2.TEST_STATUS_FAIL,
        common_pb2.TEST_STATUS_SKIPPED,
    ]
    assert result.results[2].output.metrics["reading"].double_value == 45.0


@pytest.mark.parametrize("module_id", ["uart", "nvme"])
def test_module_without_tests_still_has_results(module_id: str) -> None:
    # Zion-Client sends one bare TestResult for a module that has no test code.
    test = common_pb2.TestResult(name="availability", module_id=module_id)
    test.output.status = common_pb2.TEST_STATUS_SKIPPED
    test.output.error_message = "no test code"

    envelope = common_pb2.ResultEnvelope(module_id=module_id)
    envelope.payload.Pack(test)

    result = _convert.unpack_result(common_types.ResultEnvelope.from_proto(envelope))

    assert [t.name for t in result.results] == ["availability"]
    assert result.results[0].output.status == common_pb2.TEST_STATUS_SKIPPED
    assert result.results[0].output.error_message == "no test code"
