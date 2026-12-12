#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
VENV="$ROOT/.venv"
if ! command -v python3 >/dev/null 2>&1; then
  echo 'Python 3 is required. Install it from https://www.python.org/downloads/.' >&2
  exit 1
fi
if [[ ! -x "$VENV/bin/python" ]]; then
  python3 -m venv "$VENV"
fi
# Install the tested interface version only when missing or different.
if ! "$VENV/bin/python" -c 'from importlib.metadata import version; assert version("gallery-dl") == "1.32.22"' 2>/dev/null; then
  "$VENV/bin/python" -m pip install -r "$ROOT/requirements.txt"
fi
exec "$VENV/bin/python" "$ROOT/pinboard.py" "$@"
