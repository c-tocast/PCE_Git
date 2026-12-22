# Formatos de prompt persistente (mapeo canónico)

`compilador_de_prompts.md` describe la salida en XML; este archivo extiende la misma semántica (constraint-first, ejemplos coherentes, integridad honesta) a YAML, JSON, Markdown con frontmatter y Markdown sin frontmatter. TOML no está soportado. El hook `pce_guard.py` audita estos formatos con el mismo auditor determinista que XML.

## Secciones canónicas (orden obligatorio: `constraints` antes de `context`, `examples` y `task`)

`role`, `constraints`, `context` (opcional), `examples` (opcional, 0-3), `task`, `output_format`, `compiler_integrity_check`.
Obligatorias: `role`, `constraints` (lista no vacía), `task`, `output_format`, `compiler_integrity_check` (con `few_shot_consistent` booleano real).

## YAML / JSON

Mapa de nivel superior con esas claves en inglés. `examples` es una lista de mapas `input`/`output`. Sin anclas ni alias. JSON puede ir en un bloque ```json``` que sea todo el documento.

```yaml
role: Asistente de soporte.
constraints:
  - Prioridad 1 > Prioridad 2 > Regla base.
  - Responde solo con la información provista.
context: Tienda de ropa en línea.
examples:
  - input: Pregunta por el horario.
    output: Atendemos de 9 a 18 h.
task: Responde la consulta del cliente.
output_format: Texto breve en español.
compiler_integrity_check:
  few_shot_consistent: true
```

```json
{
  "role": "Asistente de soporte.",
  "constraints": ["Prioridad 1 > Prioridad 2 > Regla base.", "Responde solo con la información provista."],
  "task": "Responde la consulta del cliente.",
  "output_format": "Texto breve en español.",
  "compiler_integrity_check": {"few_shot_consistent": true}
}
```

## Markdown con frontmatter

Frontmatter = mapa YAML de metadatos de plataforma (Claude Code agents/skills, Copilot `.agent.md`/`.prompt.md`, Cursor `.mdc`): conserva las claves y valores del input y no inventes otros. El cuerpo usa las secciones `## ` (inglés o español, sin distinguir mayúsculas): Role/Rol, Constraints/Restricciones, Context/Contexto, Examples/Ejemplos, Task/Tarea, Output format/Formato de salida, Compiler integrity check/Verificación de integridad. `Constraints` = lista con `-`, `*` o `1.` (admite `###` internos). Cada ejemplo es un `### ` con `Input:` y `Output:` (o `**Entrada:**`/`**Salida:**`). La integridad lleva la línea `few_shot_consistent: true|false`.

````md-frontmatter
---
name: soporte
description: Agente de soporte al cliente.
---

## Role
Asistente de soporte.

## Constraints
- Prioridad 1 > Prioridad 2 > Regla base.
- Responde solo con la información provista.

## Context
Tienda de ropa en línea.

## Examples
### Ejemplo 1
Input: Pregunta por el horario.
Output: Atendemos de 9 a 18 h.

## Task
Responde la consulta del cliente.

## Output format
Texto breve en español.

## Compiler integrity check
few_shot_consistent: true
````

## Markdown sin frontmatter (estilo CLAUDE.md / AGENTS.md)

Igual que el anterior, sin bloque de frontmatter.

````md
## Rol
Asistente de soporte.

## Restricciones
- Prioridad 1 > Prioridad 2 > Regla base.
- Responde solo con la información provista.

## Tarea
Responde la consulta del cliente.

## Formato de salida
Texto breve en español.

## Verificación de integridad
few_shot_consistent: true
````

Nota TRANSIENT: es prosa plana, sin encabezados Markdown (`#`) ni líneas que empiecen con claves canónicas (`Role:`, `Task:`, `Constraints:`...); el guard las audita como PERSISTENT.
