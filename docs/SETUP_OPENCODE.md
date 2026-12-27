# Configuración de PCE + Francisco en OpenCode

Esta guía describe cómo configurar **OpenCode** para usar el servidor MCP **`Francisco-el-matematico`**, la skill **`pce-logica`** y el agente **`pce`**.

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

## 2. Instalar la configuración de OpenCode

Copia la plantilla `configs/opencode.json` a `opencode.json` en la raíz del proyecto:

```powershell
Copy-Item configs/opencode.json opencode.json
```

La plantilla configura:
- **`instructions`**: carga `.claude/skills/pce-logica/SKILL.md` como contexto base.
- **`mcp.Francisco-el-matematico`**: registra el servidor stdio local (`python -m francisco.server`) con `PYTHONPATH=.` y `PCE_DYNAMIC_SKILLS_DIR=./skills/dinamicas`.
- **`agent.pce`**: define el agente primario `pce` usando `{file:.claude/agents/pce.md}` y deshabilita `bash`, `webfetch` y `task` para mantener el aislamiento de PCE.

> **Sugerencia:** si ejecutas OpenCode fuera de un entorno virtual activado, reemplaza `"python"` en `mcp.Francisco-el-matematico.command` por `".venv/Scripts/python.exe"` (Windows) o `".venv/bin/python"` (Linux/macOS).

## 3. Guardrails en OpenCode

OpenCode restringe las herramientas de shell/red/subagentes desde la configuración `tools` del agente (`"bash": false`, `"webfetch": false`, `"task": false`).

Si deseas validar manualmente `FINALS.md` con el mismo auditor determinista de PCE antes de usarlo, ejecuta en tu terminal:

```bash
python -c "from pathlib import Path; from pce.compose.audit import audit_persistent_xml; print(audit_persistent_xml(Path('FINALS.md').read_text(encoding='utf-8')))"
```

## 4. Flujo de uso

1. Crea `INPUT.md` a partir de `INPUT.example.md`.
2. Abre OpenCode en la raíz del repositorio y selecciona el agente `pce`.
3. Sigue el flujo interactivo (`INPUT.md` → `QUESTIONS.md` → `FINALS.md`).
