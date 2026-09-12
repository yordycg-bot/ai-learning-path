# Cross-Session Learnings & Dynamic Context — AI Learning Path

This file is the single source of truth for persistent cross-client memory (Pi, OpenCode, Antigravity) within this repository.
It records user conventions, patterns learned during sessions, architectural decisions, and resolved edge cases.

---

## Technical Patterns & Invariants
- **Weekly Cadence:** Mon–Fri = atomic concept Katas (scripts in `0X-phase/`); Saturday = Integration Milestones in `projects/` (`cli-llm`, `doc-rag`, `agent-cli`); Sunday = Retrospective, Obsidian Zettels, and weekly tick.
- **Student Exclusive Authorship:** In `projects/*/docs/` and `projects/*/src/`, the student writes 100% of the agent architecture, tool schemas, prompt workflows, pseudocode, and code. The AI is strictly a Socratic peer reviewer probing for failure modes (hallucinations, loops, token spikes, security).
- **Single-Focus Invariant:** Máximo 1 pregunta o quiz reflexivo por turno.
- **Code is the Answer:** Si el usuario responde con código o salidas de consola, se anulan preguntas previas sin acumular deuda.
- **Annotations Standard:** Todo archivo de estudio/ejercicio debe documentarse con el bloque estructurado `/* @title ... */` o `# @title ...`.
