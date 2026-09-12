# Status — AI Engineering Learning Path

> Operational state and synchronization tracker. Updated at the end of each session.

## Modelo estacional (a partir de ago 31)

> Los dos roadmaps operan en **bloques estacionales**, no en paralelo ni alternados.
> - **Semestre (31 ago – 22 nov 2026):** solo `learning-path` (**LP 100%**). Este roadmap queda **pausado** — Fase 0 cerrada el 30 ago.
> - **Vacaciones (desde 23 nov 2026):** sprint de IA a ~30–35h/sem. Detalle en [`calendario.md`](calendario.md).

## Cómo operar este archivo

- **Durante el semestre:** este archivo está quieto. El estado activo de estudio es [`learning-path/learning-c/status.md`](../learning-path/learning-c/status.md).
- **Al iniciar vacaciones:** activar aquí el plan de sprint (ver `calendario.md` → Sprint de vacaciones) y abrir la primera `Current Week`.
- Cada día preguntas "¿qué toca hoy?" → se responde con la fila de hoy de *Current Week* + sus recursos.
- Al cierre de sesión: marcar `[ ]` → `[x]` en la fila del día y añadir entrada al *Session log*.
- Al terminar la semana: las filas se archivan en el *Session log* y se abre la siguiente con su plan.
- **Code-First & Inverted PBL:** La práctica arranca siempre desde el código o script experimental (`00-ai-literacy/`, `01-ai-assisted-dev/`, etc.). La teoría se consulta just-in-time cuando falla la implementación. Los conceptos de la semana desbloquean el proyecto integrador en `projects/` (ej. `cli-llm`, `rag-engine`).
- **Ergonomía de Ejecución:** Usar `just run <script.py>` y `just test <script.py>`.
- **Contrato Diario de Respuesta (Obligatorio para la IA):**
  Al preguntar "¿qué toca hoy?", el agente DEBE evaluar si corresponde a una **Kata de Concepto (Lunes a Viernes)** o a un **Milestone de Proyecto (Sábado / Días de Hito)**:

  ### 🟢 Modo A: Kata Diaria de Concepto (Lunes a Viernes)
  1. **Árbol de Contexto + Milestone Bridge:** Cadena jerárquica + **Impacto en el Proyecto** (por qué dominar esto hoy desbloquea el hito del fin de semana en `projects/`).
  2. **La Kata del Día (Reto Principal):** Objetivo conciso en 1 oración + ruta exacta del script + comando `just run <script.py>`.
  3. **Especificación Técnica (Aceptación):** APIs/Librerías clave + flujo esperado + salida y exit code.
  4. **Recurso Just-in-Time (JIT):** Enlace puntual (se abre SOLO si el intento falla).
  5. **Plantilla de Comentarios `@annotations`:** Bloque estructurado para extraer notas a Obsidian.
  6. *(Opcional)* **Stretch Goal:** Caso de borde o experimento adicional.

  ### 🟡 Modo B: Milestone de Integración de Proyecto (Sábado / Días de Hito en `projects/`)
  **Invariante de Cero Cucharas en Diseño:** En días de proyecto (`cli-llm`, `doc-rag`, `agent-cli`), la IA tiene **ESTRICTAMENTE PROHIBIDO** prefabricar la arquitectura del agente, los schemas de herramientas, los prompt pipelines o el código.
  1. **El Hito Objetivo:** Versión a alcanzar y ruta en `projects/<proyecto>/`.
  2. **Transferencia Semanal:** Conceptos de Lun–Vie a integrar y pregunta de impacto sobre el sistema de IA.
  3. **Fase 1 (Diseño por el Alumno):** Indicar al alumno que redacte en `projects/<p>/docs/` su propuesta (`Problema/Caso de Uso → Arquitectura y Componentes → Schemas de Herramientas/Prompts → Pseudocódigo Propio → Casos de Prueba`).
  4. **Pausa para Peer Review Socrático:** La IA desafía el diseño con preguntas críticas (alucinaciones, bucles infinitos, explosión de tokens, seguridad/inyección) antes de que el alumno codifique en `src/`.
  5. **Fase 2 (Implementación y Tag):** El alumno codifica en `src/`, prueba con `just run` o `pytest` y etiqueta la versión (`git tag -a vX.Y`).

---

## Template — Semana tipo

```markdown
## Current Week — Fase NN, Sem Wk (fecha–fecha)

> **Objetivo de semana:** <objetivo>. Proyecto: `projects/<proyecto>/`. Recursos completos en [`NN-phase/README.md`](NN-phase/README.md).

| Día | Tema | Archivo (intento code-first) | Recurso JIT | Zettel al cierre (IA) | Estado |
|:---|:---|:---|:---|:---|:---:|
| Lun | <tema> | `NN-phase/01-<script>.py` | [Recurso] | `AI - <tema>.md` | [ ] |
| Mar | <tema> | `NN-phase/02-<script>.py` | [Recurso] | `AI - <tema>.md` | [ ] |
| Mié | <tema> | `NN-phase/03-<script>.py` | [Recurso] | `AI - <tema>.md` | [ ] |
| Jue | <tema> | `NN-phase/04-<script>.py` | [Recurso] | `AI - <tema>.md` | [ ] |
| Vie | <tema> | `NN-phase/05-<script>.py` | [Recurso] | `AI - <tema>.md` | [ ] |
| Sáb | **Milestone Proyecto** | `projects/<proyecto>/` | [Docs] | `AI - <proyecto>.md` | [ ] |
| Dom | Cierre semanal + Tick | — | — | Revisión Zettels + abrir Wk+1 | [ ] |

- **Blockers:** none
```

---

## Current Week — Fase 0, Sem 1 (Aug 24–30)

> **Objetivo de semana:** Tokens, BPE, Context Window, Attention, Sampling y Prompting estructural. Proyecto `cli-llm` → **sprint de vacaciones (S1, desde 23 nov)**, no esta semana. Recursos completos en [`00-ai-literacy/README.md`](00-ai-literacy/README.md).

| Día | Tema | Recursos | Estado |
|-----|------|----------|--------|
| Lun 24 | **Tokens + BPE**: qué es un token, tokenización sub-palabra, por qué falla contando letras | [3Blue1Brown — But what is a GPT?](https://www.youtube.com/watch?v=wjZofJX0v4M) · [OpenAI Tokenizer](https://platform.openai.com/tokenizer) | [x] |
| Mar 25 | **Context Window + Attention**: ventana de contexto, truncamiento, atención entre tokens | [3Blue1Brown — Attention, visually explained](https://www.youtube.com/watch?v=eMlx5fFNoYc) · [IBM — What are context windows](https://www.ibm.com/think/topics/context-window) · [OpenAI — text generation](https://platform.openai.com/docs/guides/text-generation) | [x] |
| Mié 26 | **Sampling**: temperature, top_p, seed, determinismo vs creatividad | [OpenAI — Sampling](https://platform.openai.com/docs/guides/text-generation) · [Hugging Face — How to generate text](https://huggingface.co/blog/how-to-generate) | [x] |
| Jue 27 | **System prompts + Instruction Hierarchy**: separación instrucciones/datos, jerarquía de prioridad | [Anthropic — System prompts](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/system-prompts) · [OpenAI — Prompt engineering](https://platform.openai.com/docs/guides/prompt-engineering) | [x] |
| Vie 28 | **Role + Few-shot prompting**: rol, ejemplos, tradeoffs | [promptingguide.ai — Few-shot](https://www.promptingguide.ai/techniques/fewshot) · [promptingguide.ai — Roles](https://www.promptingguide.ai/techniques/roles) | [x] |
| Sáb 29 | Buffer / refuerzo + práctica OpenRouter (curl) | [OpenRouter — API docs](https://openrouter.ai/docs) · `man curl` | [ ] |
| Dom 30 | Zettels + tick Sem 1 + plan Sem 3 (cli-llm) | Zettels pendientes de la semana | [ ] |

- **Blockers:** none

---

## Zettels de la semana (Obsidian)

- [x] `AI - Tokens and Byte Pair Encoding.md` (Lun)
- [x] `AI - Transformer Context Window and Attention.md` (Mar)
- [x] `AI - Sampling Temperature and Determinism.md` (Mié)
- [x] `AI - System Prompts and Instruction Hierarchy.md` (Jue)
- [x] `AI - Few Shot Prompting Tradeoffs.md` (Vie)

---

## Prerrequisitos entre roadmaps (`learning-path` → IA)

> Por qué IA F2+ espera a las vacaciones: cada fase avanzada de IA necesita fundamentos de LP que el semestre construye. El sprint de vacaciones arrastra estos trozos just-in-time.

| Fase IA | Prerrequisito de `learning-path` |
|---------|----------------------------------|
| **F0** (cerrada) | Ninguno — independiente |
| **F1** (SDD/TDD con agentes) | Ninguno — independiente |
| **F2** (RAG / pgvector) | LP F2: Go + PostgreSQL |
| **F3** (agentes / MCP / memoria) | LP F3: Redis, concurrencia Go |
| **F4** (eval / observabilidad / seguridad) | LP F3: OpenTelemetry, Prometheus, Docker compose |
| **F5** (producción / multi-agente) | LP F3: observabilidad full, Redis caching |

---

## Session Log

- 2026-08-24 — **Sem 1 Día 1 cerrado.** Tokens + BPE: zettel `AI - Tokens and Byte Pair Encoding.md` creado en Obsidian. Recurso 3Blue1Brown + OpenAI Tokenizer. Modelo de trabajo migrado a **semanas alternadas** con `learning-path` (Sem 1 = AI, Sem 2 = learning-path).
- 2026-08-25 — **Sem 1 Día 2 cerrado.** Context Window + Attention: zettel `AI - Transformer Context Window and Attention.md` creado en Obsidian. Conceptos clave: exceso de ventana = truncamiento de tokens antiguos (compactación es estrategia de app/agente, no del modelo); atención autorregresiva pondera todos los tokens previos.

- 2026-08-26 — **Sem 1 Día 3 cerrado.** Sampling: zettel `AI - Sampling Temperature and Determinism.md` creado en Obsidian (`000 Zettelkasten/`). Conceptos clave: `temperature` (escalado de logits y aplanamiento/pronunciación de la distribución de probabilidad), `top_p` (muestreo de núcleo / *nucleus sampling*), `seed` (control del pseudo-azar para determinismo).
- 2026-08-27 — **Sem 1 Día 4 cerrado.** System prompts + Instruction Hierarchy: zettel `AI - System Prompts and Instruction Hierarchy.md` creado en Obsidian. Conceptos clave: `System Prompt` (marco de control inmutable), `User Prompt` (datos dentro del marco), `Prompt Injection` (ataques de anulación), e `Instruction Hierarchy` (el principio de diseño/entrenamiento para forzar la prioridad de las reglas del desarrollador frente a inyecciones). El diagrama Mermaid explica visualmente la separación de flujo y el aislamiento de datos.
- 2026-08-28 — **Sem 1 Día 5 cerrado.** Role + Few-shot prompting: zettel `AI - Few Shot Prompting Tradeoffs.md` creado en Obsidian (`000 Zettelkasten/`). Conceptos clave: Role Prompting (marco, tono e identidad), Few-Shot Prompting (pares input/output para guiado de formato), tradeoffs (consumo de tokens, latencia, sesgo de recencia/clase y sobreajuste). Incluye diagrama Mermaid con ciclo de evaluación y ajuste de prompt.
- 2026-08-29 — **Cambio de modelo: alternancia semanal → estacional.** Tras analizar tamaños (IA ≈ 370–400h, LP ≈ 1.800–2.000h) y la ventana real (12 semanas de semestre + ≥3 meses de vacaciones), se decide: **semestre = LP 100%** (31 ago – 22 nov), **vacaciones = sprint IA** a 30–35h/sem (desde 23 nov) con fundamentos LP just-in-time. Fase 0 cerrada el 30 ago; `cli-llm` pasa al S1 del sprint. Se elimina el hilo F1 propuesto; IA queda pausada hasta las vacaciones. Ref: `calendario.md` y prerrequisitos arriba.
