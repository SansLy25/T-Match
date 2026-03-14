#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
COMPOSE_FILE="$ROOT_DIR/docker-compose.dev.yml"
VENV_DIR="$BACKEND_DIR/.venv"
DEV_POSTGRES_PORT="${DEV_POSTGRES_PORT:-5433}"
DEV_MINIO_PORT="${DEV_MINIO_PORT:-9000}"
DEV_MINIO_CONSOLE_PORT="${DEV_MINIO_CONSOLE_PORT:-9001}"
DEV_BACKEND_PORT="${DEV_BACKEND_PORT:-8080}"

require_cmd() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "Missing required command: $1" >&2
    exit 1
  fi
}

pick_free_port() {
  local desired_port="$1"

  python3 - "$desired_port" <<'PY'
import socket
import sys

start_port = int(sys.argv[1])

for port in range(start_port, start_port + 20):
    with socket.socket() as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind(("0.0.0.0", port))
        except OSError:
            continue
        print(port)
        sys.exit(0)

print(f"No free port found near {start_port}", file=sys.stderr)
sys.exit(1)
PY
}

wait_for_port() {
  local host="$1"
  local port="$2"
  local name="$3"

  python3 - "$host" "$port" "$name" <<'PY'
import socket
import sys
import time

host = sys.argv[1]
port = int(sys.argv[2])
name = sys.argv[3]
deadline = time.time() + 60

while time.time() < deadline:
    with socket.socket() as sock:
        sock.settimeout(1)
        try:
            sock.connect((host, port))
        except OSError:
            time.sleep(1)
        else:
            print(f"{name} is ready on {host}:{port}")
            sys.exit(0)

print(f"Timed out waiting for {name} on {host}:{port}", file=sys.stderr)
sys.exit(1)
PY
}

require_cmd docker
require_cmd uv
require_cmd python3

SELECTED_BACKEND_PORT="$(pick_free_port "$DEV_BACKEND_PORT")"
if [ "$SELECTED_BACKEND_PORT" != "$DEV_BACKEND_PORT" ]; then
  echo "Port $DEV_BACKEND_PORT is busy, using $SELECTED_BACKEND_PORT for backend instead."
fi
DEV_BACKEND_PORT="$SELECTED_BACKEND_PORT"

cd "$BACKEND_DIR"

if [ ! -x "$VENV_DIR/bin/python" ]; then
  echo "Creating local virtualenv..."
  uv sync --group dev
elif ! "$VENV_DIR/bin/python" -c "import alembic, fastapi, uvicorn" >/dev/null 2>&1; then
  echo "Repairing local virtualenv..."
  uv sync --group dev
fi

echo "Starting local dependencies in Docker..."
DEV_POSTGRES_PORT="$DEV_POSTGRES_PORT" \
DEV_MINIO_PORT="$DEV_MINIO_PORT" \
DEV_MINIO_CONSOLE_PORT="$DEV_MINIO_CONSOLE_PORT" \
docker compose -f "$COMPOSE_FILE" up -d postgres minio

wait_for_port 127.0.0.1 "$DEV_POSTGRES_PORT" postgres
wait_for_port 127.0.0.1 "$DEV_MINIO_PORT" minio

echo "Running database migrations..."
POSTGRES_PORT="$DEV_POSTGRES_PORT" \
MINIO_ENDPOINT="http://localhost:$DEV_MINIO_PORT" \
MINIO_HOST="http://localhost:$DEV_MINIO_PORT" \
HOST_NAME="http://localhost:$DEV_BACKEND_PORT" \
uv run alembic upgrade head

echo "Starting backend with hot reload..."
exec env \
  POSTGRES_PORT="$DEV_POSTGRES_PORT" \
  MINIO_ENDPOINT="http://localhost:$DEV_MINIO_PORT" \
  MINIO_HOST="http://localhost:$DEV_MINIO_PORT" \
  HOST_NAME="http://localhost:$DEV_BACKEND_PORT" \
  uv run uvicorn src.presentation.api.main:app --host 0.0.0.0 --port "$DEV_BACKEND_PORT" --reload
