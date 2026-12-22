---
name: compilador_de_prompts
title_es: "Compilador de prompts (persistente y transitorio)"
title_en: "Prompt compiler (persistent and transient)"
description: "Ensambla el prompt final ya depurado: estructura XML completa constraint-first para prompts persistentes (agentes) o mensaje breve listo para chat para prompts transitorios."
category: prompting
source: "fuente: fuera de Bustamante (Prompting Self-Corrected Compiler, docs/referencia/skills_v0_logica_y_prompting.md)"
tags: [persistent_prompt, transient_prompt, constraints, contradiction, ambiguity, code]
triggers_es: ["actúa como", "eres un", "tu tarea", "siempre", "nunca", "formato", "responde con"]
triggers_en: ["act as", "you are", "your task", "always", "never", "format", "respond with"]
francisco_tools: [consistencia, verificar_reglas]
priority: 1
---

## Propósito
Convertir la intención confirmada, aclaraciones y hallazgos corregidos en el prompt final sin contradicciones, solapamientos ni ejemplos inválidos.

## Cuándo aplicar
Siempre, como último paso. El usuario elige el modo en la interfaz: **persistente** (prompt de sistema o agente reutilizable) o **transitorio** (mensaje de un solo uso).

## Procedimiento
1. Consolida: intención confirmada, restricciones reparadas, supuestos explicitados y respuestas a las aclaraciones.
2. Si hay reglas condicionales o solapadas, establece una **jerarquía de precedencia explícita** (`Prioridad 1 > Prioridad 2 > Regla base`) y fallbacks ante datos ausentes (`[DATO: …]`, `[Recipient Name]`).
3. **Persistente:** A no ser de que otro formato se haya entregado por reviewer, emite XML constraint-first: `<role>`, `<constraints>`, `<context>`, `<examples>` (0–3 pares `{input, output}`), `<task>`, `<output_format>`, más `<temporal_grounding>` (año 2026) y `<strict_grounding>` si hay documentos. Si el contexto es largo, mueve `<task>` al final. 
4. **Coherencia cruzada:** no incluyas en `<task>` ni en `<output_format>` tonos u órdenes incondicionales (p. ej. "sé amigable") que contradigan excepciones condicionales de `<constraints>`.
5. **Auditoría de `<examples>`:** cada ejemplo debe cumplir el 100% de `<constraints>` (`Subject:`/`Asunto:` obligatorio, literales entrecomillados con casing exacto y disparadores válidos). Nunca inventes entidades ausentes en `<input>`; si no cumple sin inventar datos, omítelo (`examples: []`) para mantener honesto `few_shot_consistent`.
6. **Transitorio:** mensaje natural de máximo ~180 palabras con contexto mínimo, petición concreta, restricciones clave y formato esperado, sin XML.
7. Verifica con `consistencia` o `verificar_reglas` las secciones finales y revisa etiquetas balanceadas e idioma del usuario.

## Reglas
- Las restricciones siempre preceden a las instrucciones (constraint-first).
- No inventes datos ni entidades: usa marcadores (`[DATO: …]`, `[Recipient Name]`) o la regla de respaldo acordada.
- Conserva la intención del usuario: el compilador corrige la forma y la lógica sin cambiar el objetivo.

## Ejemplo
**Entrada (persistente):** Prompt de correos con regla "saluda 'Dear [Name]'", excepción "si AMBER, tono firme", `<task>` diciendo "mantén siempre tono amigable" y ejemplo con `Dear Sarah` sin `Subject:` ni nombre en el input.
**Diagnóstico:** conflicto `<constraints>`↔`<task>`, falta jerarquía y ejemplo viola `Subject:`, literal y regla anti-invención.
**Corrección:** define `Prioridad 1 (AMBER firme) > Regla base (amigable)`, alinea `<task>` con las excepciones, usa fallback `[Recipient Name]` y añade `Subject:` o descarta el ejemplo inválido.

## Errores a evitar
- Emitir XML en modo transitorio o texto suelto en modo persistente.
- Conservar ejemplos que violan `<constraints>` o dejan `few_shot_consistent` falso.
- Contradecir en `<task>`/`<output_format>` una prioridad fijada en `<constraints>`.