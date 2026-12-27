# PCE — Prompt Checker Engineer & Francisco MCP

**PCE (Prompt Checker Engineer)** es un entorno de ingeniería y auditoría de prompts que combina un agente especializado (`pce`), una librería de 25 skills de lógica formal/informal (`pce-logica`) y **`Francisco-el-matematico`**, un servidor MCP (`stdio`) 100% determinista en Python.

## ¿Por qué validación determinista?

Los modelos de lenguaje (LLM) son excelentes para formalizar texto natural, pero cometen errores silenciosos al evaluar tablas de verdad, detectar contradicciones entre múltiples reglas condicionales, verificar silogismos categóricos o ejecutar cálculos financieros.

PCE separa estrictamente ambos mundos:
- **El LLM formaliza y redacta:** identifica premisas, reglas (`condición -> efecto`), supuestos de incompatibilidad, falacias informales y estructura el prompt final.
- **`Francisco-el-matematico` MCP decide y calcula:** ejecuta evaluación simbólica, SAT/consistencia, contraejemplos, verificación de reglas y aritmética de forma determinista (sin LLM, sin `eval`/`exec` y sin red externa salvo embeddings locales opcionales en Ollama).
- **`pce_guard.py` audita en `PreToolUse`:** bloquea herramientas prohibidas (shell, web, subagentes), protege `.env` y valida determinísticamente la estructura del prompt compilado antes de permitir su escritura en `FINALS.md`.

## Catálogo de herramientas de `Francisco-el-matematico` (37 tools)

1. **Cálculo y finanzas (`calc_core`, 29 herramientas):**
   `sumar`, `restar`, `multiplicar`, `dividir`, `potencia`, `raiz_cuadrada`, `log10`, `evaluar_expresion`, `roi`, `margen`, `markup`, `punto_equilibrio_unidades`, `cambio_porcentual`, `interes_compuesto`, `cagr`, `valor_presente`, `valor_futuro`, `van`, `tir`, `cac`, `ltv`, `cpm`, `rpm`, `tasa_engagement`, `tasa_conversion`, `regalias_ebook_kdp`, `regalias_tapa_blanda_kdp`, `convertir_moneda`, `regla_reinversion`.
2. **Lógica simbólica y silogismos (`logic_core` y `syllogism_core`, 6 herramientas):**
   - `validez_proposicional`: valida argumentos (`premisas`, `conclusion`) y devuelve contraejemplo y forma lógica (`modus_ponens`, `modus_tollens`, etc.).
   - `consistencia`: detecta satisfacibilidad o núcleo inconsistente de un conjunto de fórmulas.
   - `verificar_reglas`: verifica reglas condicionales (`{condicion, efecto}`) y `supuestos` de incompatibilidad, detectando `conflictos_solapamiento` y `reglas_inactivables`.
   - `tabla_verdad`: genera tabla de verdad completa.
   - `equivalencia`: comprueba equivalencia lógica entre dos fórmulas.
   - `silogismo`: evalúa silogismos categóricos (A/E/I/O, figura, modo y validez).
3. **Skills dinámicas / RAG local (`skills_index`, 2 herramientas):**
   - `indexar_skills_dinamicas`: indexa archivos Markdown de `skills/dinamicas/` usando embeddings locales en Ollama (`/api/embed`) y SQLite + similitud coseno (`numpy`).
   - `buscar_skills_dinamicas`: recupera hasta `k <= 5` fragmentos relevantes por consulta semántica.

## Flujo de trabajo (`INPUT.md` → `QUESTIONS.md` → `FINALS.md`)

1. **Entrada (`INPUT.md`):** copia `INPUT.example.md` a `INPUT.md` y pega el prompt a auditar (indicando modo `PERSISTENT` o `TRANSIENT` y formato deseado: `xml`, `yaml`, `json`, `md+frontmatter`, `markdown` o `plain`).
2. **Intención y skills:** PCE lee `INPUT.md`, selecciona las referencias pertinentes en `.claude/skills/pce-logica/references/` y confirma contigo la intención y formato de salida.
3. **Verificación con `Francisco-el-matematico`:** formaliza reglas y argumentos en sintaxis ASCII (`~`, `&`, `|`, `->`, `<->`) y consulta a `Francisco-el-matematico` para obtener veredictos deterministas.
4. **Confrontación (`QUESTIONS.md`):** si hay contradicciones, solapamientos, reglas inactivables, silogismos inválidos, falacias o ambigüedades críticas, PCE escribe preguntas concretas en `QUESTIONS.md` (máx. 2 rondas) y espera tus respuestas.
5. **Compilación y entrega (`FINALS.md`):** compila el prompt reparado en orden `constraint-first`, re-verifica coherencia con `Francisco-el-matematico` y guarda el resultado en `FINALS.md` (auditado automáticamente por `.claude/hooks/pce_guard.py`).

## Instalación y pruebas

Requisitos: Python `>= 3.12`.

```powershell
# Windows (PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pytest francisco/tests -q
```

```bash
# Linux / macOS
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest francisco/tests -q
```

Opcionalmente, si usas skills dinámicas con Ollama, copia `.env.example` a `.env` y ajusta `OLLAMA_HOST` y `PCE_DYNAMIC_SKILLS_DIR`.

## Guías por plataforma

- [Claude Code](docs/SETUP_CLAUDE_CODE.md) (`.mcp.json`, `--agent pce`, hook `PreToolUse` y skill `pce-logica`)
- [OpenCode](docs/SETUP_OPENCODE.md) (`opencode.json` con MCP local, agente `pce` e instrucciones)
- [Antigravity](docs/SETUP_ANTIGRAVITY.md) (registro de MCP stdio `Francisco-el-matematico`, skill y protocolo PCE)

## Integración con `Tangie_Uni_Git` y `THACREW`

- **`Tangie_Uni_Git`:** reutiliza `Francisco-el-matematico` MCP, `pce/compose/audit.py` y el hook `pce_guard.py` para validar prompts educativos y rúbricas sin contradicciones lógicas.
- **`THACREW`:** puede invocar a `Francisco-el-matematico` como servidor MCP determinista de apoyo durante diseño de especificaciones o auditorías, manteniendo aislada la sesión del agente `pce`.

## Licencia

Distribuido bajo licencia [MIT](LICENSE).
