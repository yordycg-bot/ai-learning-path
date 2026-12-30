# AI Engineering Learning Path

This repository serves as a personal sandbox and centralized codebase for my journey from Systems & Data Engineering student to **AI Systems Architect / Advanced AI Engineer**.

It operates in **seasonal blocks** with my main infrastructure & backend path located at [`/home/yordycg/workspace/personal/learning-path`](../learning-path): **semester = learning-path 100%**, **vacations = AI sprint** (see [`calendario.md`](./calendario.md)).

---

## Tech Stack & Core Tools

- **Languages:** Python (scripting, async, agent loops), Go (backend integration, microservices)
- **Model Providers & APIs:** OpenRouter, local models (Ollama)
- **Vector & Storage:** PostgreSQL (`pgvector`), Redis
- **Tooling & Agents:** OpenCode, Pi Coding Agent, Model Context Protocol (MCP)
- **Evaluation & Observability:** OpenTelemetry, LLM-as-a-judge suites, Prometheus

---

## Repository Structure

- [`00-ai-literacy/`](./00-ai-literacy/) - Tokens, tokenization, context windows, sampling parameters, prompt engineering.
- [`01-ai-assisted-dev/`](./01-ai-assisted-dev/) - Spec-Driven Development (SDD), TDD with AI, using AI coding agents (OpenCode, Pi) safely.
- [`02-llm-fundamentals/`](./02-llm-fundamentals/) - Structured outputs (JSON schema), embeddings, vector databases (`pgvector`), RAG pipeline.
- [`03-agentic-systems/`](./03-agentic-systems/) - Agent loops (Reasoning → Tool → Observation), memory, Model Context Protocol (MCP), skills.
- [`04-evaluation-obs/`](./04-evaluation-obs/) - Evaluation-driven development, golden datasets, LLM-as-a-judge, tracing with OpenTelemetry, security (prompt injection).
- [`05-production-arch/`](./05-production-arch/) - Model routing, fallbacks, cost/latency optimization, multi-agent systems, capstone.
- [`projects/`](./projects/) - Integrated portfolio projects (CLI LLM, Doc RAG, Agent CLI, Capstone).
- [`resources/`](./resources/) - Curated references, papers, videos, and Zettels.
- [`curriculum.yaml`](./curriculum.yaml) - Conceptos y evidencia esperada (el alumno aprueba).
- [`docs/tasks.md`](./docs/tasks.md) - Interfaz de metas abiertas (`planning/v1`).
- [`scripts/`](./scripts/) - Ledger local SQLite WAL y respaldo a nodo1.

El estado de sesión y la evidencia viven fuera de Git en
`${XDG_DATA_HOME:-$HOME/.local/share}/learning/ai-learning-path/ledger.db`.
Las vistas Markdown `context.md`, `status.md` y `session-log.md` son
proyecciones unidireccionales gitignored que se regeneran con `just context`.

---

## Ergonomía de Ejecución (`Justfile`)

```bash
just setup         # Comprueba entorno, Python/SQLite y scripts
just status        # Panel operativo desde el ledger local
just due           # Revisiones vencidas
just close <concepto> <tipo> <resultado> <pistas> [nota] [confianza_previa] [artefacto] [transcript] [próximo_repaso]
just session "<cierre>"  # Registra cierre de sesión en el ledger local
just context       # Regenera context.md, status.md y session-log.md
just ledger-check  # Valida currículo, ledger, proyecciones y estado fuera de Git
just backup        # Respalda el estado local a nodo1
just run <script>  # Ejecuta script Python con uv o python3
just test <script> # Ejecuta y valida el código de salida ($?)
just check <script># Comprobación de sintaxis estática
just clean         # Limpia cachés __pycache__ y temporales
```

---

## Estado previo y recuperación (v0.2)

`status.md` y `session-log.md` se retiraron de Git al adoptar el modelo de
estado local v0.2; su contenido histórico (checkboxes, notas y Session Log)
sigue disponible en el historial de Git. No se inventó contenido curricular:
el alumno decide qué migrar.

```bash
git log --oneline --diff-filter=D -- status.md session-log.md
git show <commit>^:status.md
git show <commit>^:session-log.md
```

Para migrar elementos abiertos:

1. Pasar las metas de estudio abiertas a [`docs/tasks.md`](./docs/tasks.md)
   (`planning/v1`, sin `[x]`).
2. Declarar los conceptos que se vayan a trabajar en
   [`curriculum.yaml`](./curriculum.yaml) (`concepts: []` es solo esqueleto y
   `just close` lo rechaza hasta definir el primero).
3. Registrar evidencia/cierre nuevos con `just close` y `just session` en el
   ledger local; las proyecciones se regeneran con `just context`.

## Core Principles

1. **Foundations First:** Never rely on "magic" frameworks before understanding the underlying loop, prompt structure, or protocol.
2. **Seasonal Synchronization:** Progress in this repository is synchronized operationally with your systems learning path via the local ledger/projections (gitignored) and `docs/tasks.md` — LP during the semester, AI sprint during vacations.
3. **Evaluation & Verification:** Every agentic system or RAG pipeline must be tested and evaluated quantitatively, never assumed to work.
4. **Security by Default:** Least privilege, sandboxing, and approval loops from the moment tools gain execution capabilities.
