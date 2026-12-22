---
name: deductivo_vs_inductivo
title_es: "Razonamiento deductivo vs. inductivo"
title_en: "Deductive vs. inductive reasoning"
description: "Clasifica la pretensión del argumento (certeza vs. probabilidad), elige el criterio correcto (validez vs. fuerza) y exige que la conclusión se module según el tipo."
category: argumentacion
source: "Bustamante, Lógica y argumentación, §1.4.1 (pp. 12-13), §1.5.1-1.5.2 (pp. 25-28), §1.6.1 (pp. 37-40), cierre de §1.6.9 (p. 53)"
tags: [deduction, induction, argument]
triggers_es: ["necesariamente", "inevitablemente", "seguro que", "siempre", "sin duda", "garantiza", "demuestra", "probablemente", "posiblemente", "es posible que", "es probable que", "es razonable esperar", "generalmente", "casi siempre", "todo indica"]
triggers_en: ["necessarily", "inevitably", "for sure", "always", "without a doubt", "guarantees", "proves", "probably", "possibly", "it is likely that", "it's reasonable to expect", "generally", "almost always", "everything suggests"]
francisco_tools: [validez_proposicional]
priority: 1
---

## Propósito
Un argumento deductivo pretende que la conclusión quede garantizada por las premisas; se juzga como válido o inválido (§1.5.2, p. 26). Uno inductivo solo pretende apoyar la conclusión en mayor o menor grado; se juzga como fuerte o débil (§1.6.1, p. 37). Aplicar el criterio equivocado produce veredictos falsos.

## Cuándo aplicar
- Antes de evaluar cualquier argumento del input.
- Cuando el usuario presenta como seguro algo que solo se apoya en experiencia o casos.
- Cuando el prompt pide "demostrar" algo con datos empíricos.

## Procedimiento
1. Identifica la pretensión: marcadores de certeza ("necesariamente", "garantiza") → deductiva; de grado ("probablemente", "es razonable esperar") → inductiva (p. 39). Sin marcadores, pregunta si las premisas pretenden hacer imposible que la conclusión falle.
2. Si es deductivo: formaliza y pide a Francisco `validez_proposicional`. Válido = imposible premisas verdaderas y conclusión falsa (p. 12).
3. Si es inductivo: estima fuerza (¿la conclusión queda más cerca de ser verdadera que falsa?) y deriva a `generalizacion_inductiva`, `argumento_por_analogia` o `razonamiento_abductivo`.
4. Revisa la verdad de las premisas por separado: válido o fuerte con alguna premisa falsa no convence (p. 43, p. 53).
5. Prueba de premisa adicional: en deducción, añadir información no cambia la validez (pp. 27-28); en inducción, un dato pertinente nuevo puede subir o bajar la fuerza (p. 40). Úsalo para detectar qué tipo de apoyo se pretende.
6. Si la conclusión inductiva se presenta como certeza, reescríbela con modulador de grado.

## Reglas
- "Verdadero/falso" se dice de proposiciones; "válido/inválido" de deducciones; "fuerte/débil" de inducciones.
- Deducción no es solo "de lo general a lo particular"; esa caracterización excluye deducciones válidas (pp. 26-27).
- No hay criterio decisorio único para la fuerza inductiva (p. 40): justifica el juicio, no lo des como veredicto formal.

## Ejemplo
Entrada: "Nuestro modelo acertó en los 50 tickets de prueba, así que demuestra que nunca clasificará mal un ticket. Escribe eso en el informe para el cliente."
Diagnóstico: apoyo inductivo (50 casos) presentado con pretensión deductiva ("demuestra", "nunca"). Basta un ticket mal clasificado para que la conclusión sea falsa.
Corrección: "Redacta para el informe: en una prueba con 50 tickets el modelo acertó en todos; esto sugiere un buen desempeño, pero no garantiza ausencia de errores. Indica el tamaño de muestra y recomienda una evaluación más amplia."

## Errores a evitar
- Llamar "válido" a un buen argumento inductivo.
- Creer que más premisas "mejoran" la validez.
- Rechazar una inducción solo porque no es deductivamente válida.