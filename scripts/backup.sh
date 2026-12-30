#!/usr/bin/env bash
# Backup privado del estado local de aprendizaje (SQLite WAL + proyecciones).
# En nodo1 copia local; en otros nodos usa rsync por SSH a nodo1.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
STATE_DIR="$(python3 "$ROOT/scripts/learning.py" state-dir)"
SPOKE="${SPOKE:-$(basename "$STATE_DIR")}"
DEST_DIR="$HOME/backups/learning/$SPOKE"

mkdir -p "$STATE_DIR" "$DEST_DIR"

if [[ "$(hostname)" == "nodo1" ]]; then
    rsync -a --delete "$STATE_DIR/" "$DEST_DIR/"
    echo "✓ backup local: $DEST_DIR"
    exit 0
fi

if ! ssh -o BatchMode=yes -o ConnectTimeout=5 nodo1 true 2>/dev/null; then
    echo "✗ no puedo reach nodo1 por SSH; estado sin backup remoto" >&2
    exit 1
fi

rsync -a --delete "$STATE_DIR/" "nodo1:~/backups/learning/$SPOKE/"
echo "✓ backup remoto: nodo1:~/backups/learning/$SPOKE/"
