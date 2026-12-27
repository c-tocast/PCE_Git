# Configuración de PCE + Francisco en Antigravity

Esta guía explica cómo conectar el servidor MCP **`Francisco-el-matematico`** y cargar las reglas de **PCE** y **`pce-logica`** en **Antigravity**.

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

## 2. Registrar el servidor MCP `Francisco-el-matematico`

Usa `configs/antigravity-mcp.json` como referencia para añadir `Francisco-el-matematico` a la configuración de servidores MCP de Antigravity:

```json
{
  "mcpServers": {
    "Francisco-el-matematico": {
      "command": "python",
      "args": ["-m", "francisco.server"],
      "env": {
        "PYTHONPATH": ".",
        "PCE_DYNAMIC_SKILLS_DIR": "./skills/dinamicas"
      }
    }
  }
}
```

> **Nota:** si Antigravity no inicia desde el entorno virtual activado, usa la ruta al ejecutable del entorno virtual del proyecto (`.venv/Scripts/python.exe` en Windows o `.venv/bin/python` en Linux/macOS) y establece el directorio de trabajo en la raíz del repositorio.

## 3. Cargar la skill `pce-logica` y el protocolo PCE

1. En el espacio de trabajo del repositorio, indica al agente que siga el protocolo definido en `.claude/agents/pce.md` y el índice de `.claude/skills/pce-logica/SKILL.md`.
2. Mantén la regla dura de verificación determinista: ningún veredicto lógico o numérico debe emitirse sin llamar primero a las herramientas MCP de `Francisco-el-matematico` (`consistencia`, `verificar_reglas`, `validez_proposicional`, `silogismo`, `evaluar_expresion`, etc.).
3. Si utilizas hooks compatibles con `PreToolUse` en tu flujo, apunta el comando a `python .claude/hooks/pce_guard.py` para auditar automáticamente las escrituras sobre `FINALS.md`.

## 4. Flujo de trabajo

1. Copia `INPUT.example.md` a `INPUT.md` con el prompt a evaluar.
2. Inicia la sesión de análisis para generar `QUESTIONS.md` (si hay ambigüedades o fallos lógicos) y compilar el prompt final en `FINALS.md`.
