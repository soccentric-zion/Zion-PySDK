# Getting started with Zion-PySDK

## Prerequisites

- Make and `uv` (or Docker for the `docker-*` targets).
- Zion-HAL checked out next to this repository to regenerate bindings.
- A reachable Zion-Client HalService for live examples.

## Build

```bash
make setup   # virtualenv and editable install
make gen     # regenerate bindings from Zion-HAL/protos
make build   # sdist and wheel in Docker
```

## Run

Scripts are in [zion-sdk/examples](../zion-sdk/examples/), for example `01_connect_and_discover.py`, run with the virtualenv from `make setup`.

## Test

```bash
make test    # stub check and pytest
make check   # lint, typecheck and tests
```

## Troubleshooting

- Generated bindings may cover more than the current HAL and Client implement.
