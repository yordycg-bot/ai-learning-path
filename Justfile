# Justfile — AI Engineering Learning Path
# Automatización ergonómica para ejecución, pruebas y ledger local v0.2.

set shell := ["bash", "-uc"]

default:
    @just --list

# Comprueba que el entorno de estudio, Python/SQLite y los scripts estén listos
setup:
    #!/usr/bin/env bash
    set -euo pipefail
    command -v python3 >/dev/null || { echo "Falta python3"; exit 1; }
    python3 -c 'import sqlite3' || { echo "Falta sqlite3 en Python"; exit 1; }
    test -f scripts/learning.py || { echo "Falta scripts/learning.py"; exit 1; }
    test -f scripts/backup.sh || { echo "Falta scripts/backup.sh"; exit 1; }
    echo "✓ AI Learning Path listo. Estado local: $(python3 scripts/learning.py state-dir)"

# Muestra el panel operativo desde el ledger local
status:
    @python3 scripts/learning.py status

# Muestra las revisiones vencidas del ledger local
due:
    @python3 scripts/learning.py due

# Registra una evaluación: just close <concepto> <tipo> <resultado> <pistas> [nota] [confianza_previa] [artefacto] [transcript] [próximo_repaso]
close concept kind result hints note="" conf_pre="" artifact="" transcript="" next_review="":
    #!/usr/bin/env bash
    set -euo pipefail
    args=(--concept {{quote(concept)}} --kind {{quote(kind)}} --result {{quote(result)}} --hints {{quote(hints)}})
    if [[ -n {{quote(note)}} ]]; then args+=(--note {{quote(note)}}); fi
    if [[ -n {{quote(conf_pre)}} ]]; then args+=(--conf-pre {{quote(conf_pre)}}); fi
    if [[ -n {{quote(artifact)}} ]]; then args+=(--artifact {{quote(artifact)}}); fi
    if [[ -n {{quote(transcript)}} ]]; then args+=(--transcript {{quote(transcript)}}); fi
    if [[ -n {{quote(next_review)}} ]]; then args+=(--next-review {{quote(next_review)}}); fi
    python3 scripts/learning.py close "${args[@]}"

# Registra el cierre de sesión en el ledger local
session note:
    @python3 scripts/learning.py session --note {{quote(note)}}

# Regenera las proyecciones Markdown unidireccionales (context.md, status.md, session-log.md)
context:
    @python3 scripts/learning.py context

# Valida currículo, ledger SQLite, proyecciones y frontera de estado fuera de Git
ledger-check:
    @python3 scripts/learning.py check

# Sincroniza el estado local a nodo1 (local en nodo1; rsync por SSH en otros nodos)
backup:
    @bash scripts/backup.sh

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
