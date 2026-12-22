---
name: falacias_informales_de_presuncion
title_es: "Falacias informales de presunción"
title_en: "Informal fallacies of presumption"
description: "Detecta supuestos injustificados escondidos en el planteamiento: falso dilema, pregunta compleja, petición de principio, pendiente resbaladiza, apelación a la ignorancia y causa falsa."
category: falacias_informales
source: "fuente: fuera de Bustamante (catálogo clásico de lógica informal)"
tags: [false_dilemma, loaded_question, circular, slippery_slope, ignorance, causal, implicit_premise]
triggers_es: ["o … o", "solo hay dos opciones", "por qué sigue", "si no …, entonces", "terminará", "nadie ha demostrado", "no hay pruebas de que no", "desde que", "después de", "porque es así"]
triggers_en: ["either … or", "only two options", "why does it keep", "if we don't", "will end up", "nobody has proven", "since we", "after we", "because it is"]
francisco_tools: [consistencia]
priority: 2
---

## Propósito
Detectar planteamientos que **presuponen** algo no demostrado, de modo que la conclusión parece inevitable solo porque el supuesto quedó oculto.

## Cuándo aplicar
Cuando el prompt reduce opciones, encadena consecuencias extremas, da por hecho un problema, o infiere causa de una simple sucesión temporal.

## Procedimiento
1. Reconstruye el supuesto oculto (ver la skill de premisas implícitas).
2. Clasifica:
   - `falso_dilema`: se presentan dos opciones como las únicas cuando hay otras.
   - `pregunta_compleja`: la pregunta da por cierto algo no establecido ("¿por qué tu código sigue rompiendo X?").
   - `peticion_de_principio`: la conclusión aparece, reformulada, entre las premisas (razonamiento circular).
   - `pendiente_resbaladiza`: una cadena de consecuencias cada vez peores sin justificar cada eslabón.
   - `apelacion_ignorancia`: algo es verdadero porque no se probó que fuera falso, o al revés.
   - `causa_falsa`: se toma la sucesión temporal o la correlación por causalidad.
3. Para el falso dilema, formaliza las opciones como átomos y verifica con `consistencia` si las restricciones del prompt realmente excluyen las alternativas. Si no las excluyen, el dilema es falso.
4. Reescribe el prompt explicitando el supuesto como **hipótesis por verificar** o abriendo las alternativas.

## Reglas
- Un dilema es legítimo si las opciones son exhaustivas por definición (p. ej., `p | ~p`).
- En causa falsa, pide evidencia del mecanismo o de una comparación controlada antes de concluir.
- La pendiente resbaladiza no es falaz si cada paso tiene respaldo; evalúa eslabón por eslabón.

## Ejemplo
**Entrada:** "O migramos todo a microservicios este mes o el proyecto colapsará y perderemos a todos los clientes. Planifica la migración."
**Diagnóstico:** `falso_dilema` (hay alternativas: modularizar, migrar por partes) + `pendiente_resbaladiza` (del "no migrar" al colapso total sin eslabones justificados).
**Corrección:** "Evalúa tres opciones para resolver los problemas de escalabilidad actuales (enuméralos): mantener el monolito con mejoras, modularizar o migrar por partes. Compáralas en costo, riesgo y tiempo, y recomienda una."

## Errores a evitar
- Tratar toda pregunta con presupuesto como falaz: si el presupuesto ya está establecido en el contexto, es legítima.
- Usar `consistencia` sin antes traducir las opciones a fórmulas con un glosario claro.