#!/usr/bin/env bash
# Build all three packages into dist/, with the dashboard bundled into the bluemage wheel.
set -euo pipefail
cd "$(dirname "$0")/.."

(cd frontend && npm ci && npm run build)
rm -rf server/src/bluemage/dashboard dist
# Copied in only for the build: left in the source tree, it would change how a dev
# server and the tests behave.
trap 'rm -rf server/src/bluemage/dashboard' EXIT
cp -R frontend/dist server/src/bluemage/dashboard

uv build --all-packages --out-dir dist
ls -l dist
