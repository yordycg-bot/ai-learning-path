# Justfile — AI Engineering Learning Path
# Automatización ergonómica para ejecución y pruebas de IA / Python.

set shell := ["bash", "-uc"]

default:
    @just --list

# Muestra el panel operativo actual de status.md
status:
    @head -n 50 status.md

# Ejecuta un script de Python con uv o python3
run FILE:
    #!/usr/bin/env bash
    set -euo pipefail
    FILE="{{FILE}}"
    if [ ! -f "$FILE" ]; then
        echo "Error: archivo '$FILE' no encontrado."
        exit 1
    fi
    if command -v uv &>/dev/null; then
        uv run "$FILE"
    else
        python3 "$FILE"
    fi

# Ejecuta y valida el código de retorno
test FILE:
    #!/usr/bin/env bash
    set -euo pipefail
    FILE="{{FILE}}"
    echo "==> Testeando $FILE..."
    just run "$FILE"
    RET=$?
    echo "==> Código de retorno (exit code): $RET"
    exit $RET

# Comprueba la sintaxis de Python
check FILE:
    @python3 -m py_compile {{FILE}}
    @echo "✓ Sintaxis Python correcta en {{FILE}}"

# Limpia cachés de Python y temporales
clean:
    @rm -rf __pycache__ .pytest_cache .ruff_cache build/ *.out
    @find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    @echo "✓ Caches y temporales eliminados."
