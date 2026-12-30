#!/usr/bin/env python3
"""Ledger local v0.2 del template de aprendizaje.

El estado vive fuera de Git en SQLite (WAL) bajo:
  ${XDG_DATA_HOME:-$HOME/.local/share}/learning/<repo>/ledger.db

`context.md`, `status.md` y `session-log.md` son proyecciones unidireccionales
regenerables con `just context`; nunca se editan a mano.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import subprocess
import sys
import time
import uuid
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CURRICULUM = ROOT / "curriculum.yaml"
CONTEXT = ROOT / "context.md"
STATUS = ROOT / "status.md"
SESSION_LOG = ROOT / "session-log.md"
TASKS = ROOT / "docs" / "tasks.md"
CONTEXT_MAX_LINES = 40

VALID_KINDS = ("recall", "explain", "apply", "create")
VALID_RESULTS = ("pass", "partial", "fail")
VALID_TIERS = ("core", "support", "edge")
VALID_LANES = ("drill", "track", "capstone", "exam")
REQUIRED_CONCEPT_FIELDS = (
    "id",
    "title",
    "definition",
    "why",
    "terms",
    "requires",
    "examples",
    "practice",
    "evidence",
    "sources",
    "tier",
    "lane",
)
PROJECTION_HEADER = "No editar a mano"

SCHEMA = """
CREATE TABLE IF NOT EXISTS evidence (
    id TEXT PRIMARY KEY,
    ts TEXT NOT NULL,
    concept TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('recall', 'explain', 'apply', 'create')),
    result TEXT NOT NULL CHECK (result IN ('pass', 'partial', 'fail')),
    hints INTEGER NOT NULL DEFAULT 0 CHECK (hints BETWEEN 0 AND 5),
    conf_pre INTEGER CHECK (conf_pre IS NULL OR conf_pre BETWEEN 1 AND 5),
    artifact TEXT NOT NULL DEFAULT '',
    transcript TEXT NOT NULL DEFAULT '',
    note TEXT NOT NULL DEFAULT '',
    next_review TEXT
);
CREATE INDEX IF NOT EXISTS idx_evidence_concept_kind
    ON evidence(concept, kind, ts);

CREATE TABLE IF NOT EXISTS sessions (
    id TEXT PRIMARY KEY,
    ts TEXT NOT NULL,
    note TEXT NOT NULL,
    artifact TEXT NOT NULL DEFAULT '',
    transcript TEXT NOT NULL DEFAULT ''
);
"""

UUID7_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-7[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"
)
TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$")


def repo_name() -> str:
    override = os.environ.get("LEARNING_REPO")
    if override:
        return override
    try:
        raw = subprocess.check_output(
            ["git", "-C", str(ROOT), "worktree", "list", "--porcelain"],
            text=True,
            stderr=subprocess.DEVNULL,
        )
        for line in raw.splitlines():
            if line.startswith("worktree "):
                return Path(line.split(" ", 1)[1]).name
    except Exception:
        pass
    return ROOT.name


def state_dir() -> Path:
    explicit = os.environ.get("LEARNING_STATE_DIR")
    if explicit:
        return Path(explicit).expanduser()
    xdg = os.environ.get("XDG_DATA_HOME")
    base = Path(xdg).expanduser() if xdg else Path.home() / ".local" / "share"
    return base / "learning" / repo_name()


def db_path() -> Path:
    return state_dir() / "ledger.db"


def uuid7() -> str:
    ms = int(time.time() * 1000) & ((1 << 48) - 1)
    rand = int.from_bytes(os.urandom(10), "big")
    value = (
        (ms << 80)
        | (0x7 << 76)
        | (((rand >> 68) & 0xFFF) << 64)
        | (0b10 << 62)
        | (rand & ((1 << 62) - 1))
    )
    return str(uuid.UUID(int=value))


def iso_utc(moment: datetime) -> str:
    return (
        moment.astimezone(timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z")
    )


def parse_day(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return None


def today_utc() -> date:
    return datetime.now(timezone.utc).date()


def connect() -> sqlite3.Connection:
    directory = state_dir()
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        directory.chmod(0o700)
    except OSError:
        pass
    db = db_path()
    created = not db.exists()
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA synchronous = NORMAL")
    conn.execute("PRAGMA busy_timeout = 5000")
    conn.executescript(SCHEMA)
    conn.commit()
    if created:
        try:
            db.chmod(0o600)
        except OSError:
            pass
    return conn


def load_curriculum() -> dict:
    if not CURRICULUM.exists():
        return {"goal": "", "concepts": []}
    text = CURRICULUM.read_text(encoding="utf-8")
    try:
        import yaml
    except ImportError:
        yaml = None
    if yaml is not None:
        try:
            data = yaml.safe_load(text) or {}
        except Exception as exc:
            raise SystemExit(f"curriculum.yaml inválido: {exc}") from exc
    else:
        try:
            raw = subprocess.check_output(
                ["yq", "-o=json", ".", str(CURRICULUM)], text=True
            )
        except (OSError, subprocess.CalledProcessError) as exc:
            raise SystemExit(
                "No puedo leer curriculum.yaml: instala PyYAML o yq"
            ) from exc
        data = json.loads(raw)
    if isinstance(data, list):
        data = {"concepts": data}
    if not isinstance(data, dict):
        raise SystemExit("curriculum.yaml: la raíz debe ser un mapa")
    data.setdefault("concepts", [])
    return data


def fetch_evidence(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute(
        "SELECT id, ts, concept, kind, result, hints, conf_pre, artifact, "
        "transcript, note, next_review FROM evidence ORDER BY ts, id"
    ).fetchall()
    return [dict(row) for row in rows]


def fetch_sessions(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute(
        "SELECT id, ts, note, artifact, transcript FROM sessions "
        "ORDER BY ts DESC, id DESC"
    ).fetchall()
    return [dict(row) for row in rows]


def latest(rows: list[dict]) -> dict[tuple[str, str], dict]:
    out: dict[tuple[str, str], dict] = {}
    for row in sorted(rows, key=lambda item: (item.get("ts", ""), item.get("id", ""))):
        out[(row.get("concept", ""), row.get("kind", ""))] = row
    return out


def is_mastered(rows: dict[tuple[str, str], dict], concept_id: str) -> bool:
    def ok(kind: str) -> bool:
        row = rows.get((concept_id, kind))
        return bool(
            row and row.get("result") == "pass" and row.get("hints", 0) == 0
        )

    return ok("recall") and ok("explain") and ok("apply")


def write_projections(conn: sqlite3.Connection, data: dict) -> tuple[int, int, int]:
    rows = fetch_evidence(conn)
    sessions = fetch_sessions(conn)
    concepts = data.get("concepts") or []
    latest_rows = latest(rows)
    today = today_utc()

    due: list[tuple[date, str, str]] = []
    for (concept, kind), row in latest_rows.items():
        day = parse_day(row.get("next_review"))
        if day and day <= today:
            due.append((day, concept, kind))
    due.sort()

    core = [
        concept
        for concept in concepts
        if isinstance(concept, dict) and concept.get("tier") == "core"
    ]
    mastered = [
        concept for concept in core if is_mastered(latest_rows, concept.get("id"))
    ]
    mastered_ids = {concept.get("id") for concept in mastered}
    with_evidence = {row.get("concept") for row in rows}
    learning = [
        concept
        for concept in core
        if concept.get("id") in with_evidence
        and concept.get("id") not in mastered_ids
    ]
    next_concept = next(
        (concept for concept in core if concept.get("id") not in mastered_ids), None
    )
    calibrated = [row for row in rows if isinstance(row.get("conf_pre"), int)]
    calibration: float | None = None
    if calibrated:
        score = {"pass": 3, "partial": 2, "fail": 1}
        gaps = [
            abs(row["conf_pre"] - score.get(row.get("result"), 2))
            for row in calibrated
        ]
        calibration = sum(gaps) / len(gaps)

    context_lines = [
        f"# Context — {repo_name()}",
        f"> Generado por `just context` el {today.isoformat()}. {PROJECTION_HEADER}.",
        "",
        "## Goal",
        data.get("goal") or "—",
        "",
        "## Vencidas",
    ]
    if due:
        context_lines.extend(
            f"- {day.isoformat()} · {concept} · {kind}"
            for day, concept, kind in due[:8]
        )
    else:
        context_lines.append("- Ninguna")
    context_lines.extend(["", "## Siguiente"])
    if next_concept:
        context_lines.append(
            f"- {next_concept.get('id')} — {next_concept.get('title', '')}"
        )
    else:
        context_lines.append("- —")
    context_lines.extend(
        ["", "## Regla", "- Si no hay evidencia, no hay avance.", ""]
    )
    context_text = "\n".join(context_lines)
    CONTEXT.write_text(context_text, encoding="utf-8")

    status_lines = [
        f"# Status — {repo_name()}",
        f"> Generado por `just context` el {today.isoformat()} desde el ledger local. {PROJECTION_HEADER}.",
        "",
        "## Goal",
        data.get("goal") or "—",
        "",
        "## Resumen",
        (
            f"- Conceptos: {len(concepts)} · core: {len(core)} · "
            f"dominados: {len(mastered)} · en curso: {len(learning)}"
        ),
        f"- Revisiones vencidas: {len(due)}",
        (
            f"- Siguiente: {next_concept.get('id')} — {next_concept.get('title', '')}"
            if next_concept
            else "- Siguiente: —"
        ),
    ]
    if calibration is not None:
        status_lines.append(f"- Calibración media: {calibration:.2f}")
    status_lines.extend(
        [
            f"- Ledger local: `{db_path()}`",
            "",
            "## Comandos",
            "- Registrar evidencia: `just close <concepto> <tipo> <resultado> <pistas> [nota]`",
            "- Registrar cierre: `just session \"<cierre>\"`",
            "- Regenerar proyecciones: `just context`",
            "",
        ]
    )
    status_text = "\n".join(status_lines)
    STATUS.write_text(status_text, encoding="utf-8")

    log_lines = [
        f"# Session Log — {repo_name()}",
        f"> Proyección unidireccional del ledger local (`just context`). {PROJECTION_HEADER}.",
        "",
        "---",
        "",
    ]
    if sessions:
        for session in sessions:
            log_lines.append(
                f"- **{session['ts']}** — {session['note']} (`{session['id']}`)"
            )
    else:
        log_lines.append("- *(Sin sesiones registradas en el ledger local.)*")
    log_lines.append("")
    log_text = "\n".join(log_lines)
    SESSION_LOG.write_text(log_text, encoding="utf-8")
    return (
        len(context_text.splitlines()),
        len(status_text.splitlines()),
        len(log_text.splitlines()),
    )


def cmd_close(args: argparse.Namespace) -> int:
    data = load_curriculum()
    concepts = {
        concept.get("id")
        for concept in data.get("concepts") or []
        if isinstance(concept, dict) and concept.get("id")
    }
    if not concepts:
        raise SystemExit(
            "curriculum.yaml sin conceptos: define al menos un concepto antes "
            "de registrar evidencia."
        )
    if args.concept not in concepts:
        raise SystemExit(
            f"Concepto desconocido: {args.concept}. Añádelo a curriculum.yaml."
        )
    if not 0 <= args.hints <= 5:
        raise SystemExit("hints debe estar entre 0 y 5")
    if args.conf_pre is not None and not 1 <= args.conf_pre <= 5:
        raise SystemExit("conf-pre debe estar entre 1 y 5")
    if args.next_review:
        next_day = parse_day(args.next_review)
        if next_day is None:
            raise SystemExit(f"next-review inválido: {args.next_review}")
        next_review = next_day.isoformat()
    else:
        now_date = datetime.now(timezone.utc).date()
        delta = 7 if (args.result == "pass" and args.hints == 0) else 1
        next_review = (now_date + timedelta(days=delta)).isoformat()

    now = datetime.now(timezone.utc)
    row = {
        "id": uuid7(),
        "ts": iso_utc(now),
        "concept": args.concept,
        "kind": args.kind,
        "result": args.result,
        "hints": args.hints,
        "conf_pre": args.conf_pre,
        "artifact": args.artifact,
        "transcript": args.transcript,
        "note": args.note,
        "next_review": next_review,
    }
    conn = connect()
    try:
        conn.execute(
            "INSERT INTO evidence (id, ts, concept, kind, result, hints, conf_pre, "
            "artifact, transcript, note, next_review) "
            "VALUES (:id, :ts, :concept, :kind, :result, :hints, :conf_pre, "
            ":artifact, :transcript, :note, :next_review)",
            row,
        )
        conn.commit()
    finally:
        write_projections(conn, data)
        conn.close()
    print(json.dumps(row, ensure_ascii=False))
    return 0


def cmd_session(args: argparse.Namespace) -> int:
    note = (args.note or "").strip()
    if not note:
        raise SystemExit("Sesión vacía: pasa una nota de cierre.")
    row = {
        "id": uuid7(),
        "ts": iso_utc(datetime.now(timezone.utc)),
        "note": note,
        "artifact": args.artifact,
        "transcript": args.transcript,
    }
    data = load_curriculum()
    conn = connect()
    try:
        conn.execute(
            "INSERT INTO sessions (id, ts, note, artifact, transcript) "
            "VALUES (:id, :ts, :note, :artifact, :transcript)",
            row,
        )
        conn.commit()
    finally:
        write_projections(conn, data)
        conn.close()
    print(json.dumps(row, ensure_ascii=False))
    return 0


def cmd_due(_args: argparse.Namespace) -> int:
    conn = connect()
    try:
        rows = latest(fetch_evidence(conn))
    finally:
        conn.close()
    today = today_utc()
    due = []
    for (concept, kind), row in rows.items():
        day = parse_day(row.get("next_review"))
        if day and day <= today:
            due.append((day, concept, kind, row))
    due.sort()
    if not due:
        print("Sin revisiones vencidas.")
        return 0
    print(f"{'fecha':10}  {'concepto':32}  {'tipo':9}  resultado  pistas")
    for day, concept, kind, row in due:
        print(
            f"{day.isoformat():10}  {concept:32}  {kind:9}  "
            f"{row.get('result', ''):9}  {row.get('hints', '')}"
        )
    return 0


def cmd_status(_args: argparse.Namespace) -> int:
    data = load_curriculum()
    conn = connect()
    try:
        rows = fetch_evidence(conn)
    finally:
        conn.close()
    concepts = data.get("concepts") or []
    latest_rows = latest(rows)
    core = [
        concept
        for concept in concepts
        if isinstance(concept, dict) and concept.get("tier") == "core"
    ]
    mastered = [
        concept for concept in core if is_mastered(latest_rows, concept.get("id"))
    ]
    mastered_ids = {concept.get("id") for concept in mastered}
    with_evidence = {row.get("concept") for row in rows}
    learning = [
        concept
        for concept in core
        if concept.get("id") in with_evidence
        and concept.get("id") not in mastered_ids
    ]
    today = today_utc()
    due_count = sum(
        1
        for row in latest_rows.values()
        if parse_day(row.get("next_review"))
        and parse_day(row.get("next_review")) <= today
    )
    next_concept = next(
        (concept for concept in core if concept.get("id") not in mastered_ids), None
    )
    print(f"Goal: {data.get('goal', '—')}")
    print(
        f"Conceptos: {len(concepts)} · core: {len(core)} · "
        f"dominados: {len(mastered)} · en curso: {len(learning)}"
    )
    print(f"Revisiones vencidas: {due_count}")
    if next_concept:
        print(f"Siguiente: {next_concept.get('id')} — {next_concept.get('title', '')}")
    else:
        print("Siguiente: —")
    calibrated = [row for row in rows if isinstance(row.get("conf_pre"), int)]
    if calibrated:
        score = {"pass": 3, "partial": 2, "fail": 1}
        gaps = [
            abs(row["conf_pre"] - score.get(row.get("result"), 2))
            for row in calibrated
        ]
        print(f"Calibración media: {sum(gaps) / len(gaps):.2f}")
    if CONTEXT.exists():
        print(f"context.md: {len(CONTEXT.read_text(encoding='utf-8').splitlines())} líneas")
    print(f"Ledger local: {db_path()}")
    return 0


def cmd_context(_args: argparse.Namespace) -> int:
    data = load_curriculum()
    conn = connect()
    try:
        context_lines, status_lines, log_lines = write_projections(conn, data)
    finally:
        conn.close()
    print(f"✓ {CONTEXT.relative_to(ROOT)} ({context_lines} líneas)")
    print(f"✓ {STATUS.relative_to(ROOT)} ({status_lines} líneas)")
    print(f"✓ {SESSION_LOG.relative_to(ROOT)} ({log_lines} líneas)")
    return 0


def validate_curriculum(data: dict) -> list[str]:
    errors: list[str] = []
    concepts = data.get("concepts") or []
    if not isinstance(concepts, list):
        return ["curriculum.yaml: concepts debe ser una lista"]
    all_ids = {
        concept.get("id")
        for concept in concepts
        if isinstance(concept, dict) and concept.get("id")
    }
    seen_ids: set[str] = set()
    for index, concept in enumerate(concepts):
        prefix = f"concepto #{index + 1}"
        if not isinstance(concept, dict):
            errors.append(f"{prefix}: debe ser un mapa")
            continue
        concept_id = concept.get("id")
        if not concept_id:
            errors.append(f"{prefix}: falta id")
            continue
        if concept_id in seen_ids:
            errors.append(f"{concept_id}: id duplicado")
        seen_ids.add(concept_id)
        for field in REQUIRED_CONCEPT_FIELDS:
            if field not in concept or concept.get(field) in (None, ""):
                errors.append(f"{concept_id}: falta {field}")
        if concept.get("tier") not in VALID_TIERS:
            errors.append(f"{concept_id}: tier inválido")
        if concept.get("lane") not in VALID_LANES:
            errors.append(f"{concept_id}: lane inválido")
        requires = concept.get("requires")
        if requires is not None and not isinstance(requires, list):
            errors.append(f"{concept_id}: requires debe ser lista")
        elif isinstance(requires, list):
            for requirement in requires:
                if requirement not in all_ids:
                    errors.append(
                        f"{concept_id}: prerequisito inexistente {requirement}"
                    )
        evidence = concept.get("evidence")
        if not isinstance(evidence, dict) or not evidence:
            errors.append(f"{concept_id}: evidence debe ser un mapa no vacío")
        elif concept.get("tier") == "core" and not evidence.get("explain"):
            errors.append(f"{concept_id}: core requiere evidence.explain")
        for field in ("terms", "practice", "examples", "sources"):
            value = concept.get(field)
            if value is not None and not isinstance(value, list):
                errors.append(f"{concept_id}: {field} debe ser lista")
    graph = {
        concept.get("id"): list(concept.get("requires") or [])
        for concept in concepts
        if isinstance(concept, dict) and concept.get("id")
    }
    visiting: set[str] = set()
    done: set[str] = set()

    def visit(node: str, path: list[str]) -> None:
        if node in done:
            return
        if node in visiting:
            errors.append(f"ciclo: {' -> '.join(path + [node])}")
            return
        visiting.add(node)
        for requirement in graph.get(node, []):
            if requirement in graph:
                visit(requirement, path + [node])
        visiting.remove(node)
        done.add(node)

    for node in graph:
        visit(node, [])
    return errors


def validate_ledger(conn: sqlite3.Connection, data: dict) -> list[str]:
    errors: list[str] = []
    integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
    if integrity != "ok":
        errors.append(f"ledger: integrity_check={integrity}")
    journal = str(conn.execute("PRAGMA journal_mode").fetchone()[0]).lower()
    if journal != "wal":
        errors.append(f"ledger: journal_mode={journal}, esperado wal")
    concept_ids = {
        concept.get("id")
        for concept in data.get("concepts") or []
        if isinstance(concept, dict) and concept.get("id")
    }
    for row in fetch_evidence(conn):
        rid = str(row.get("id") or "")
        if not UUID7_RE.match(rid):
            errors.append(f"evidence {rid!r}: id no es UUIDv7")
        ts = str(row.get("ts") or "")
        if not TS_RE.match(ts):
            errors.append(f"evidence {rid}: ts no es UTC completo (Z)")
        if row.get("kind") not in VALID_KINDS:
            errors.append(f"evidence {rid}: kind inválido")
        if row.get("result") not in VALID_RESULTS:
            errors.append(f"evidence {rid}: result inválido")
        hints = row.get("hints")
        if not isinstance(hints, int) or not 0 <= hints <= 5:
            errors.append(f"evidence {rid}: hints inválido")
        conf = row.get("conf_pre")
        if conf is not None and (
            not isinstance(conf, int) or not 1 <= conf <= 5
        ):
            errors.append(f"evidence {rid}: conf_pre inválido")
        if row.get("concept") not in concept_ids:
            errors.append(
                f"evidence {rid}: concepto fuera de curriculum {row.get('concept')!r}"
            )
        if row.get("next_review") and parse_day(row["next_review"]) is None:
            errors.append(f"evidence {rid}: next_review inválido")
    for session in fetch_sessions(conn):
        rid = str(session.get("id") or "")
        if not UUID7_RE.match(rid):
            errors.append(f"session {rid!r}: id no es UUIDv7")
        ts = str(session.get("ts") or "")
        if not TS_RE.match(ts):
            errors.append(f"session {rid}: ts no es UTC completo (Z)")
        if not str(session.get("note") or "").strip():
            errors.append(f"session {rid}: note vacía")
    return errors


def validate_gitignore() -> list[str]:
    path = ROOT / ".gitignore"
    if not path.exists():
        return ["falta .gitignore"]
    lines = {line.strip() for line in path.read_text(encoding="utf-8").splitlines()}
    required = (
        "context.md",
        "status.md",
        "session-log.md",
        "evidence/",
        "sessions/",
        "*.db",
        "*.sqlite*",
    )
    return [
        f".gitignore no ignora {pattern}"
        for pattern in required
        if pattern not in lines
    ]


def validate_tasks() -> list[str]:
    if not TASKS.exists():
        return ["falta docs/tasks.md"]
    errors: list[str] = []
    for lineno, line in enumerate(
        TASKS.read_text(encoding="utf-8").splitlines(), 1
    ):
        if re.match(r"^\s*[-*]\s+\[[xX]\]", line):
            errors.append(f"docs/tasks.md:{lineno}: no se permiten tareas [x]")
    return errors


def validate_tracked_state() -> list[str]:
    if not (ROOT / ".git").exists():
        return []
    try:
        out = subprocess.check_output(
            [
                "git",
                "-C",
                str(ROOT),
                "ls-files",
                "--",
                "status.md",
                "session-log.md",
                "context.md",
                "evidence",
                "sessions",
                "*.db",
                "*.db-wal",
                "*.db-shm",
                "*.sqlite*",
            ],
            text=True,
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        return []
    tracked = [line for line in out.splitlines() if line.strip()]
    if tracked:
        return [f"estado mutable trackeado en Git: {', '.join(tracked)}"]
    return []


def validate_projections() -> list[str]:
    errors: list[str] = []
    if CONTEXT.exists():
        text = CONTEXT.read_text(encoding="utf-8")
        if len(text.splitlines()) > CONTEXT_MAX_LINES:
            errors.append(f"context.md supera {CONTEXT_MAX_LINES} líneas")
        if PROJECTION_HEADER not in text:
            errors.append("context.md no parece una proyección generada")
    for path in (STATUS, SESSION_LOG):
        if path.exists():
            text = path.read_text(encoding="utf-8")
            if PROJECTION_HEADER not in text:
                errors.append(
                    f"{path.name} no parece una proyección generada"
                )
    return errors


def cmd_check(_args: argparse.Namespace) -> int:
    errors: list[str] = []
    if not CURRICULUM.exists():
        errors.append("falta curriculum.yaml")
    data = load_curriculum()
    errors.extend(validate_curriculum(data))
    if db_path().exists():
        conn = connect()
        try:
            errors.extend(validate_ledger(conn, data))
        finally:
            conn.close()
    errors.extend(validate_gitignore())
    errors.extend(validate_tasks())
    errors.extend(validate_projections())
    errors.extend(validate_tracked_state())
    if errors:
        for error in errors:
            print(f"✗ {error}")
        return 1
    concepts = data.get("concepts") or []
    evidence_count = "0"
    session_count = "0"
    if db_path().exists():
        conn = connect()
        try:
            evidence_count = str(
                conn.execute("SELECT COUNT(*) FROM evidence").fetchone()[0]
            )
            session_count = str(
                conn.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
            )
        finally:
            conn.close()
    print(
        f"✓ curriculum ({len(concepts)} conceptos), ledger "
        f"({evidence_count} evidencias, {session_count} sesiones), "
        "proyecciones y estado local fuera de Git"
    )
    return 0


def cmd_state_dir(_args: argparse.Namespace) -> int:
    print(state_dir())
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Ledger local de aprendizaje v0.2")
    sub = parser.add_subparsers(dest="command", required=True)

    close = sub.add_parser("close", help="registra una evaluación en el ledger")
    close.add_argument("--concept", required=True)
    close.add_argument("--kind", required=True, choices=VALID_KINDS)
    close.add_argument("--result", required=True, choices=VALID_RESULTS)
    close.add_argument("--hints", type=int, default=0)
    close.add_argument("--conf-pre", type=int)
    close.add_argument("--artifact", default="")
    close.add_argument("--transcript", default="")
    close.add_argument("--note", default="")
    close.add_argument("--next-review")
    close.set_defaults(func=cmd_close)

    session = sub.add_parser("session", help="registra un cierre de sesión")
    session.add_argument("--note", required=True)
    session.add_argument("--artifact", default="")
    session.add_argument("--transcript", default="")
    session.set_defaults(func=cmd_session)

    sub.add_parser("due", help="revisiones vencidas").set_defaults(func=cmd_due)
    sub.add_parser("status", help="panel operativo").set_defaults(func=cmd_status)
    sub.add_parser("context", help="regenera proyecciones Markdown").set_defaults(
        func=cmd_context
    )
    sub.add_parser("check", help="valida currículo, ledger y proyecciones").set_defaults(
        func=cmd_check
    )
    sub.add_parser("state-dir", help="muestra el directorio de estado local").set_defaults(
        func=cmd_state_dir
    )

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
