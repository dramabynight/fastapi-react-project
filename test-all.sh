#!/usr/bin/env bash

# test-all.sh — Unified test runner for backend and frontend
#
# Purpose:
# - Run the complete suite across backend and frontend in one command
# - Include type checking and coverage where available
# - Keep behavior provider-agnostic and aligned with backend/docs/CI_CD_SETUP.md
#
# Usage:
#   ./test-all.sh
#
# Notes:
# - Ensures Python deps (uv) and frontend deps (bun) are installed locally
# - Installs Playwright browsers on first run if missing
# - Exits non-zero on failures

set -euo pipefail

ROOT_DIR=$(cd "$(dirname "$0")" && pwd)
ORIG_DIR=$(pwd)

info() { echo "[INFO] $*"; }
warn() { echo "[WARN] $*"; }
err()  { echo "[ERROR] $*" 1>&2; }

################################################################################
# Backend
################################################################################
info 'Running backend tests and quality checks...'
cd "$ROOT_DIR/backend"

# Sync deps (fast if already synced)
if command -v uv >/dev/null 2>&1; then
  uv sync -q || true
else
  warn 'uv not found; please install uv from https://docs.astral.sh/uv/'
fi

# Lint (Ruff)
if command -v uv >/dev/null 2>&1; then
  uv run --with ruff ruff check . || warn 'Ruff check failed or not available'
else
  warn 'Skipping ruff check because uv is not available'
fi

# Tests (pytest) with coverage
if command -v uv >/dev/null 2>&1; then
  uv run \
    --with pytest \
    --with pytest-asyncio \
    --with httpx \
    --with pytest-cov \
    pytest tests/ --tb=short --cov=. --cov-report=term-missing
else
  err 'Cannot run backend tests without uv; aborting.'
  exit 1
fi

cd "$ROOT_DIR"

################################################################################
# Frontend
################################################################################
info 'Running frontend tests and checks...'
cd "$ROOT_DIR/frontend"

# Install deps
if command -v bun >/dev/null 2>&1; then
  bun install --silent
else
  err 'bun is required for frontend; install from https://bun.sh'
  exit 1
fi

# TypeScript type check
bun run type-check

# Unit/Integration tests (Vitest) with coverage
CI=true bunx vitest run --coverage

# Ensure Playwright browsers are installed (first run)
if ! bunx playwright --version >/dev/null 2>&1; then
  info 'Installing Playwright browsers (first run)...'
  bunx playwright install --with-deps
fi

# E2E tests (Playwright) — use alternate port to avoid local conflicts
CI=true PORT=3010 bunx playwright test

cd "$ORIG_DIR"

info 'All tests and checks completed successfully.'
