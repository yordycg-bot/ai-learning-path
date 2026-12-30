#!/usr/bin/env bash
# Backup privado del estado local de aprendizaje (SQLite WAL + proyecciones).
# En nodo1 copia local; en otros nodos usa rsync por SSH a nodo1.
set -euo pipefail
umask 077

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
STATE_DIR="$(python3 "$ROOT/scripts/learning.py" state-dir)"
SPOKE="${SPOKE:-$(basename "$STATE_DIR")}"
DEST_DIR="$HOME/backups/learning/$SPOKE"

mkdir -p "$STATE_DIR" "$DEST_DIR"
chmod 700 "$STATE_DIR" "$DEST_DIR" 2>/dev/null || true

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT
chmod 700 "$TMP_DIR"

DB="$STATE_DIR/ledger.db"
if [[ -f "$DB" ]]; then
    if command -v sqlite3 >/dev/null 2>&1; then
        sqlite3 "$DB" ".backup '$TMP_DIR/ledger.db'"
    else
        python3 - "$DB" "$TMP_DIR/ledger.db" <<'PY'
import sqlite3
import sys

src = sqlite3.connect(sys.argv[1])
dst = sqlite3.connect(sys.argv[2])
try:
    src.backup(dst)
finally:
    dst.close()
    src.close()
PY
    fi
fi

# Copia cualquier otro archivo local sin los ficheros vivos de SQLite.
if [[ -d "$STATE_DIR" ]]; then
    while IFS= read -r -d '' item; do
        base="$(basename "$item")"
        case "$base" in
            ledger.db | ledger.db-wal | ledger.db-shm) continue ;;
        esac
        cp -a "$item" "$TMP_DIR/$base"
    done < <(find "$STATE_DIR" -mindepth 1 -maxdepth 1 -print0)
fi

if [[ "$(hostname)" == "nodo1" ]]; then
    rsync -a --delete "$TMP_DIR/" "$DEST_DIR/"
    echo "✓ backup local: $DEST_DIR"
    exit 0
fi

if ! ssh -o BatchMode=yes -o ConnectTimeout=5 nodo1 true 2>/dev/null; then
    echo "✗ no puedo reach nodo1 por SSH; estado sin backup remoto" >&2
    exit 1
fi

rsync -a --delete "$TMP_DIR/" "nodo1:~/backups/learning/$SPOKE/"
echo "✓ backup remoto: nodo1:~/backups/learning/$SPOKE/"
