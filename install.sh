#!/usr/bin/env bash
set -euo pipefail

AGENT="${1:-all}"
TARGET="${2:-.}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Error: python3 is required to run install.sh" >&2
  exit 1
fi

python3 "$SCRIPT_DIR/cli/android_skills.py" install --agent "$AGENT" --target "$TARGET"
