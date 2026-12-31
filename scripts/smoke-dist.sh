#!/usr/bin/env bash
# Install the built wheels into a clean venv and check they work as installed:
# test the artifact, not the source tree. Run scripts/build-dist.sh first.
set -euo pipefail
cd "$(dirname "$0")/.."

work=$(mktemp -d)
server_pid=""
cleanup() {
  if [[ -n "$server_pid" ]]; then
    kill "$server_pid" 2>/dev/null || true
    wait "$server_pid" 2>/dev/null || true
  fi
  rm -rf "$work"
}
trap cleanup EXIT

uv venv --quiet "$work/venv"
uv pip install --quiet --python "$work/venv/bin/python" dist/*.whl
bin="$work/venv/bin"

# Run from an empty directory, so nothing in the checkout can be picked up.
cd "$work"
export BLUEMAGE_DATABASE_URL="sqlite:///$work/smoke.db"

echo "--- bluemage db upgrade (no alembic.ini)"
"$bin/bluemage" db upgrade
"$bin/bluemage" seed > /dev/null

echo "--- bluemage serve: API and bundled dashboard"
port=8765
"$bin/bluemage" serve --port "$port" > "$work/serve.log" 2>&1 &
server_pid=$!
for _ in $(seq 1 50); do
  curl -fsS "http://127.0.0.1:$port/health" > /dev/null 2>&1 && break
  sleep 0.2
done
curl -fsS "http://127.0.0.1:$port/health"; echo
curl -fsS "http://127.0.0.1:$port/api/projects" | grep -q '"CHK"'
curl -fsS "http://127.0.0.1:$port/runs" | grep -qi '<!doctype html>' \
  || { echo "dashboard not served"; cat "$work/serve.log"; exit 1; }

echo "--- pytest-bluemage is registered with pytest"
cat > test_smoke.py <<'PY'
import pytest

@pytest.mark.case("CHK-1")
def test_ok():
    pass
PY
"$bin/python" -m pytest -q -p no:cacheprovider --bluemage-offline results.json \
  --bluemage-project CHK test_smoke.py
grep -q '"CHK-1"' results.json

echo "--- bluemage-worker"
"$bin/bluemage-worker" --help > /dev/null

echo "smoke OK"
