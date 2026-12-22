---
name: problemas_de_razonamiento_logico
title_es: "Problemas de razonamiento lógico: restricciones, eliminación y consistencia"
title_en: "Logic puzzles: constraints, elimination and consistency"
description: "Cuando el prompt pide asignar, ordenar o planificar bajo varias restricciones, numéralas, formalízalas y verifica con consistencia que tengan al menos una solución antes de pedírsela a la IA."
category: logica_proposicional
source: "Bustamante, Lógica y argumentación, §2.7 (pp. 95-103)"
tags: [constraints, contradiction, implicit_premise, ambiguity]
triggers_es: ["asigna", "ordena", "organiza", "calendario", "horario", "cada uno", "exactamente", "no puede", "debe ir antes", "inmediatamente después", "ninguno", "a la vez"]
triggers_en: ["assign", "schedule", "arrange", "each", "exactly", "cannot", "must come before", "right after", "at the same time", "no two"]
francisco_tools: [consistencia]
priority: 2
---

## Propósito
Los problemas lógicos dan datos breves pero muy entrelazados; se resuelven numerando las premisas, volcándolas en una tabla y eliminando casillas hasta que solo queda una opción, contrastando cada inferencia con las restricciones (§2.7, pp. 95-98, 101-103). En un prompt, ese mismo método revela restricciones que chocan (no hay solución) o que dejan el resultado indeterminado.

## Cuándo aplicar
- El usuario pide a la IA asignar personas a tareas, ordenar eventos, armar horarios o turnos con condiciones.
- Hay condiciones como «exactamente uno», «no puede», «antes/después de», «inmediatamente».

## Procedimiento
1. Separa y numera cada restricción (P1, P2…), incluidas las implícitas («una tarea por persona», «sin repetir»).
2. Elige átomos `persona_tarea` o `evento_posicion`; no pases de 12 por llamada (divide el problema si hace falta).
3. Traduce: «Ana no hace QA» → `~ana_qa`; «alguien hace QA» → disyunción; «no ambos» → `~(x & y)`.
4. Llama `consistencia(formulas=[...])`. Si `consistente: false`, `nucleo_inconsistente` da las restricciones que chocan: muéstralas al usuario.
5. Si es consistente pero la tarea exige solución única, añade la pregunta del usuario como fórmula y vuelve a comprobar; si queda indeterminado, pide UN dato más.
6. En el prompt final, lista las restricciones numeradas y la exigencia de que la IA verifique cada una.

## Reglas
- Toda restricción implícita de unicidad debe escribirse; sin ella el problema cambia.
- Una inferencia vale solo si es compatible con TODAS las restricciones (p. 96).
- Las relaciones de orden («entre G y P hay dos huecos») pueden admitir dos disposiciones: regístralas como disyunción (p. 102).

## Ejemplo
Entrada: «Asigna a Ana, Beto y Carla las tareas frontend, backend y QA, una por persona. Ana no hace frontend ni backend. Carla se encarga de QA.»
Diagnóstico: `consistencia(formulas=["~ana_front", "~ana_back", "ana_front | ana_back | ana_qa", "carla_qa", "~(ana_qa & carla_qa)"])` → `consistente: false`; el núcleo incluye las cinco: Ana solo puede hacer QA, pero QA ya es de Carla.
Corrección: «Asigna a Ana, Beto y Carla una tarea distinta cada uno entre frontend, backend y QA. Restricciones: (1) Ana no hace frontend; (2) Carla hace QA. Verifica ambas en la respuesta.» (Pregunta al usuario cuál de las dos restricciones sobre Ana relajar.)

## Errores a evitar
- Pedir a la IA que «resuelva» un conjunto inconsistente: inventará una respuesta.
- Olvidar las restricciones implícitas de unicidad.
- Formalizar con más de 12 átomos en una sola llamada.
- Decidir la consistencia «a ojo»: lo dice Francisco.