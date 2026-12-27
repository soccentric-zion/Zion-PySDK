# Zion-PySDK

## Overview

Zion-PySDK is the Python SDK of Zion (package `zion-sdk`, import `zion_sdk`), a gRPC client for the HalService endpoint. It runs on a laptop or other external machine.

## How it fits

![How Zion-PySDK fits in](docs/diagrams/system.drawio.svg)

It connects to the HalService of Zion-Client over gRPC, and its bindings are generated from `protos/` in Zion-HAL.

## Getting started

See [Getting started](docs/getting-started.md).

Background and reference: [docs/overview.md](docs/overview.md).

## License

Dual licensed: AGPL-3.0-only (see [LICENSE](LICENSE)), or a production license for closed-source products (contact info@soccentric.com). Third-party code keeps its own license.
