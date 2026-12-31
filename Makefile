# Zion-PySDK — top-level orchestration (uv-managed)
#
# Uses `uv` (https://github.com/astral-sh/uv) for fast, reproducible venvs.
#
# Usage:
#   make            # setup + check (lint + typecheck + test)
#   make setup      # create uv venv and install zion-sdk[dev] in editable mode
#   make gen        # regenerate proto + dataclass bindings
#   make gen-check  # fail if committed stubs are stale (regen → diff → revert)
#   make gen-clean  # wipe generated stubs + full regen
#   make test       # run pytest suite
#   make lint       # ruff
#   make typecheck  # mypy --strict
#   make check      # lint + typecheck + test
#   make build      # build wheel + sdist in Docker
#   make shell      # drop into a uv-activated subshell
#   make clean      # remove build artefacts
#   make distclean  # also remove the venv

.DEFAULT_GOAL := help

SHELL        := /bin/bash
.SHELLFLAGS  := -eu -o pipefail -c

UV           ?= uv
DOCKER_IMAGE ?= ghcr.io/astral-sh/uv:bookworm-slim
VENV         ?= .venv
SDK_DIR      := zion-sdk
STAMP_DIR    := $(VENV)/.stamps
INSTALL_STAMP := $(STAMP_DIR)/installed

# Generated output directory (must match tools/gen_proto.py OUT_DIR)
PROTO_OUT    := $(SDK_DIR)/src/zion_sdk/_proto
# Source of the bindings: the Zion-HAL checkout next to this repo.
HAL_PROTOS   := ../Zion-HAL/protos
# protoc finds the mypy plugins on PATH, wherever the venv is.
GEN_ENV      := PATH="$(abspath $(VENV))/bin:$$PATH"

# ANSI colours
ifneq (,$(findstring xterm,$(TERM)))
  C_BOLD := \033[1m
  C_OK   := \033[32m
  C_DIM  := \033[2m
  C_END  := \033[0m
else
  C_BOLD :=
  C_OK   :=
  C_DIM  :=
  C_END  :=
endif

define banner
	@printf "$(C_BOLD)==> %s$(C_END)\n" "$(1)"
endef

# ── Aggregate ─────────────────────────────────────────────────────────────────
.PHONY: all help check
all: check


check: lint typecheck test ## Run lint + typecheck + test

# ── Environment ───────────────────────────────────────────────────────────────
.PHONY: setup venv install
setup: $(INSTALL_STAMP) ## Create uv venv + install zion-sdk[dev] in editable mode

venv: $(VENV)/bin/python ## Create the virtualenv only

$(VENV)/bin/python:
	$(call banner,Creating uv venv at $(VENV))
	@$(UV) venv $(VENV)

$(INSTALL_STAMP): $(VENV)/bin/python $(SDK_DIR)/pyproject.toml
	$(call banner,Installing zion-sdk[dev] in editable mode via uv)
	@$(UV) pip install --python $(VENV)/bin/python -e "$(SDK_DIR)[dev]"
	@mkdir -p $(STAMP_DIR)
	@touch $(INSTALL_STAMP)

# ── Proto generation ──────────────────────────────────────────────────────────
.PHONY: gen gen-check gen-clean

gen: $(INSTALL_STAMP) ## Regenerate proto + dataclass bindings from Zion-HAL/protos
	$(call banner,Regenerating proto bindings)
	@$(GEN_ENV) $(VENV)/bin/python $(SDK_DIR)/tools/gen_proto.py
	$(call banner,Regenerating dataclass bindings)
	@$(GEN_ENV) $(VENV)/bin/python $(SDK_DIR)/tools/gen_types.py

gen-check: $(INSTALL_STAMP) ## Fail if committed stubs are stale
	$(call banner,Checking proto stubs are up-to-date)
	@$(GEN_ENV) $(VENV)/bin/python $(SDK_DIR)/tools/gen_check.py

gen-clean: ## Wipe generated stubs and do a full clean regen
	$(call banner,Removing generated stubs)
	@rm -rf $(PROTO_OUT)
	@$(MAKE) gen

# ── Tests + linting ───────────────────────────────────────────────────────────
.PHONY: test lint typecheck docker-image build

test: $(INSTALL_STAMP) gen-check ## Check the stubs, then run pytest with coverage
	$(call banner,Running test suite)
	@cd $(SDK_DIR) && ../$(VENV)/bin/python -m pytest tests \
		--cov=zion_sdk --cov-report=term-missing -q

lint: $(INSTALL_STAMP) ## Run ruff
	$(call banner,Linting with ruff)
	@$(VENV)/bin/python -m ruff check $(SDK_DIR)/src/zion_sdk

typecheck: $(INSTALL_STAMP) ## Run mypy --strict
	$(call banner,Type-checking with mypy --strict)
	@$(VENV)/bin/python -m mypy --strict --config-file $(SDK_DIR)/pyproject.toml $(SDK_DIR)/src/zion_sdk

docker-image: docker-install ## Ensure the Docker builder image is available before building
	@docker image inspect $(DOCKER_IMAGE) >/dev/null 2>&1 || docker pull $(DOCKER_IMAGE)

build: docker-image ## Build sdist + wheel in Docker (emerges in $(SDK_DIR)/dist on the host)
	$(call banner,Building distribution artefacts in Docker)
	@docker run --rm -u $$(id -u):$$(id -g) -e HOME=/tmp -e UV_CACHE_DIR=/tmp/uv-cache -v $(CURDIR):/workspace -w /workspace \
		$(DOCKER_IMAGE) \
		sh -c "cd $(SDK_DIR) && uv build --out-dir dist ."

docker-build: build ## Alias for build (fleet standard — Docker build)

.PHONY: docker-build

# ── Convenience ───────────────────────────────────────────────────────────────
.PHONY: shell
shell: $(INSTALL_STAMP) ## Drop into a uv-activated subshell
	@source $(VENV)/bin/activate && exec $${SHELL:-bash}

# ── Cleanup ───────────────────────────────────────────────────────────────────
.PHONY: clean distclean
clean: ## Remove build artefacts (keeps venv)
	@rm -rf $(SDK_DIR)/build $(SDK_DIR)/dist $(SDK_DIR)/*.egg-info
	@rm -rf $(SDK_DIR)/.pytest_cache $(SDK_DIR)/.mypy_cache $(SDK_DIR)/.ruff_cache
	@rm -rf $(SDK_DIR)/htmlcov $(SDK_DIR)/.coverage
	@find $(SDK_DIR) -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

distclean: clean ## Also remove the uv venv
	$(call banner,Removing venv)
	@rm -rf $(VENV) $(STAMP_DIR)

# ── Fleet-standard aliases ────────────────────────────────────────────────────
# Same verbs mean the same thing in every repo; these forward to this
# repo's own targets rather than duplicating their recipes.
.PHONY: install
install: setup ## Alias for setup

# ── Help ──────────────────────────────────────────────────────────────────────
# Targets are self-documenting: text after `## ` on a target line is picked up
# by `make help` automatically, so the listing can never drift from the rules.
.PHONY: help
help: ## Show this help
	@printf '\n  \033[1m%s\033[0m\n' 'Zion-PySDK'
	@printf '  Usage: make <target> [VAR=value ...]\n'
	@printf '\n'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z0-9_.\/-]+:.*?## / { printf "    \033[36m%-24s\033[0m %s\n", $$1, $$2 }' $(MAKEFILE_LIST)
	@printf '\n'

.PHONY: docker-install docker-test docker-lint
docker-install: ## Verify Docker is installed and usable without sudo
	@command -v docker >/dev/null 2>&1 || { echo "ERROR: Docker is not installed. Ask an admin to install it and add $$(id -un) to the docker group."; exit 1; }
	@docker info >/dev/null 2>&1 || { echo "ERROR: cannot reach the Docker daemon as $$(id -un). Add this user to the docker group."; exit 1; }

docker-test: docker-install ## Run make test inside python:3.12 (no host Python/uv needed)
	$(call banner,Running test suite in Docker)
	@docker run --rm -u $$(id -u):$$(id -g) -e HOME=/tmp -v $(CURDIR):/workspace -w /workspace \
		$(if $(wildcard $(HAL_PROTOS)),-v $(abspath $(HAL_PROTOS)):/Zion-HAL/protos:ro) python:3.12-bookworm \
		sh -c 'pip install -q --user uv && PATH=/tmp/.local/bin:$$PATH make test'

docker-lint: docker-install ## Run make lint inside python:3.12 (no host Python/uv needed)
	@docker run --rm -u $$(id -u):$$(id -g) -e HOME=/tmp -v $(CURDIR):/workspace -w /workspace python:3.12-bookworm \
		sh -c 'pip install -q --user uv && PATH=/tmp/.local/bin:$$PATH make lint'

# Standard fleet target: run the same stages as .basecamp.yml locally.
.PHONY: ci
ci: ## Run the Basecamp pipeline stages locally (setup, build, test, lint)
	@./bootstrap.sh
