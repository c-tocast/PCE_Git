# Configuración de PCE + Francisco en Claude Code

Esta guía explica cómo ejecutar el agente **PCE** (`claude --agent pce`) con el servidor MCP **`Francisco-el-matematico`**, la skill **`pce-logica`** y el guardrail **`PreToolUse`** (`pce_guard.py`).

## 1. Preparar el entorno Python

Desde la raíz del repositorio:

```powershell
# Windows (PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

```bash
# Linux / macOS
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Verifica que el servidor arranque y los tests pasen:

```bash
pytest francisco/tests -q
```

## 2. Registrar el servidor MCP `Francisco-el-matematico`

Copia la plantilla portable `configs/claude-code.mcp.json` a `.mcp.json` en la raíz del repositorio:

```powershell
Copy-Item configs/claude-code.mcp.json .mcp.json
```

> **Nota para Linux/macOS:** en `.mcp.json`, cambia `"command": ".venv/Scripts/python.exe"` por `".venv/bin/python"` (o `"python3"` si usas el entorno activo).

El archivo `.claude/settings.json` ya habilita `Francisco-el-matematico` automáticamente (`{"enabledMcpjsonServers": ["Francisco-el-matematico"]}`).

## 3. Estructura de agente, skill y hook

El repositorio ya incluye en `.claude/`:
- `.claude/agents/pce.md`: definición del agente `pce` con la lista completa de 37 herramientas `mcp__Francisco-el-matematico__*`, sin herramientas de terminal/web/subagentes.
- `.claude/skills/pce-logica/`: índice (`SKILL.md`) y 25 referencias de lógica formal, informal y compilación de prompts.
- `.claude/hooks/pce_guard.py` + `.claude/hooks/pce_formats.py`: hook `PreToolUse` configurado en el frontmatter de `pce.md` mediante `python .claude/hooks/pce_guard.py`.

Asegúrate de que `python` en tu `PATH` (o el Python del entorno activo) corresponda a Python 3.12+ con PyYAML instalado para que el hook `pce_guard.py` pueda auditar formatos `yaml`/`json`/`markdown` en `FINALS.md`.

## 4. Ejecutar una sesión de PCE

1. Copia `INPUT.example.md` a `INPUT.md` y escribe tu prompt a revisar.
2. Inicia Claude Code en la raíz del proyecto con el agente `pce`:
   ```bash
   claude --agent pce
   ```
3. Pídele que analice `INPUT.md`. PCE confirmará el modo (`PERSISTENT` o `TRANSIENT`) y la intención, consultará a `Francisco-el-matematico`, escribirá dudas en `QUESTIONS.md` si detecta fallos y entregará el prompt auditado en `FINALS.md`.
