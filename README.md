# Zion-PySDK

Python SDK for running Zion hardware tests over gRPC.

Zion-PySDK provides the package `zion-sdk`, imported as `zion_sdk`. It runs on a laptop, test bench or other machine and calls the `HalService` endpoint of Zion-Client on the device (AMD Zynq UltraScale+ (Kria KV260 and KR260)). Use it for test scripts that do not need Zion-Server.

## Features

- Connect to a device and list its peripherals
- Single tests, monitoring streams, event-triggered runs and long-running sessions
- Pause and resume of a running test
- Typed configuration and result classes for 53 hardware modules, generated from the Zion-HAL protobuf files
- Exceptions for connection, configuration, timeout and test errors; a failed test is a normal result, not an exception
- Type hints throughout, checked with `mypy --strict`

## Status

- Tested by the repository: the API against an in-process fake `HalService`. No board is needed.
- Not recorded: any test result against AMD Zynq UltraScale+ (Kria KV260 and KR260) hardware or a running Zion-Client.
- `connect()` has no TLS or token option. Use the SDK on a trusted lab network.
- There is no command-line tool. The package is not recorded as published on PyPI; install it from this repository.

## Quick start

You need:

- Python 3.10 or later
- [uv](https://docs.astral.sh/uv/) and Make for development, or only pip to use the SDK
- A device that runs Zion-Client, reachable from your machine

```bash
git clone https://github.com/soccentric-zion/Zion-PySDK.git
cd Zion-PySDK
make setup                # development environment in .venv
```

To install the SDK in your own environment instead:

```bash
pip install ./zion-sdk
```

Then list the peripherals of a device:

```bash
.venv/bin/python zion-sdk/examples/01_connect_and_discover.py <board-ip>:50052
```

## Usage

Use the address of the board and the `HalService` port of Zion-Client, 50052 by default. This is not the Zion-Server port.

```python
import zion_sdk

with zion_sdk.connect("192.168.1.50:50052") as dev:
    print(dev.peripherals())
    result = dev.peripheral("imu").run_oneshot()
    for test in result.results:
        print(test.name, test.output.status.name)
        for key, value in test.output.metrics.items():
            print(" ", key, zion_sdk.metric_value(value))
```

| Call | Purpose |
|---|---|
| `connect(address, timeout=5.0)` | Open a connection and return a `Device`; the address must include the port |
| `dev.peripherals()`, `dev.module_info(id)` | List module ids, or read one entry |
| `dev.peripheral(id)` | Return a `Peripheral` |
| `run_oneshot()`, `self_test()` | Run once and return the result |
| `monitor(period_ms, duration_s)` | Yield results at an interval |
| `arm_event(...)` | Yield results when a condition is met |
| `start_long_running()`, `query_long_running()`, `stop_long_running()` | Control a background session |
| `pause()`, `resume()` | Pause or resume the running test |
| `metric_value(value)` | Convert a metric to a Python value |

The test calls are methods of `Peripheral`. A device runs one test at a time per connection. All SDK exceptions derive from `zion_sdk.IVVError`.

## Commands

| Command | Purpose |
|---|---|
| `make setup` | Create `.venv` with uv and install the SDK in editable mode with development tools |
| `make test` | Check the generated files, then run pytest with coverage |
| `make lint`, `make typecheck` | Run ruff, or `mypy --strict` |
| `make check` | Run lint, type check and tests |
| `make build` | Build the sdist and wheel in Docker, into `zion-sdk/dist` |
| `make gen` | Regenerate the bindings from `../Zion-HAL/protos` |
| `make gen-check` | Fail if the committed bindings are out of date |
| `make docker-test`, `make docker-lint` | Run the tests or the linter in a container, without Python on the host |
| `make clean`, `make distclean` | Remove build output, or the virtual environment as well |
| `make help` | List all targets |

`make gen` and `make gen-check` need Zion-HAL checked out next to this repository.

## Testing

```bash
make check
```

The tests start a fake `HalService` on a local port and cover connection, discovery, each run mode and type conversion. They do not show that a module works on hardware.

## Repository layout

| Path | Contents |
|---|---|
| `zion-sdk/src/zion_sdk/` | The SDK; `_proto/` and `types/` are generated, do not edit them |
| `zion-sdk/examples/` | Seven scripts, from discovery to a small application |
| `zion-sdk/tests/` | Tests and the fake `HalService` |
| `zion-sdk/tools/` | Binding generators and check |
| `zion-sdk/pyproject.toml` | Package metadata and dependencies |
| `docs/` | Guides and the system diagram |
| `bootstrap.sh` | Runs the CI stages (`make ci`) |

## How it fits

![How Zion-PySDK fits in](docs/diagrams/system.drawio.svg)

It connects to the HalService of Zion-Client over gRPC, and its bindings are generated from `protos/` in Zion-HAL.

## Documentation

- [Getting started](docs/getting-started.md)
- [Overview](docs/overview.md)
- [Package README](zion-sdk/README.md)
- [Examples](zion-sdk/examples/README.md)
- [Changelog](CHANGELOG.md)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Report security problems as described in [SECURITY.md](SECURITY.md), not in a public issue.

## License

Dual licensed: AGPL-3.0-only ([LICENSE](LICENSE)) or a [proprietary license](LICENSE-PROPRIETARY.md). Third-party code keeps its own license.
