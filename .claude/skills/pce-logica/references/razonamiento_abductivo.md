---
name: razonamiento_abductivo
title_es: "Razonamiento abductivo (inferencia a la mejor explicación)"
title_en: "Abductive reasoning (inference to the best explanation)"
description: "Detecta cuando se infiere una causa a partir de una regla y un efecto observado y se la presenta como cierta; exige tratarla como hipótesis y considerar causas alternativas."
category: induccion
source: "Bustamante, Lógica y argumentación, §1.6.9 (pp. 52-53); relación con §1.2 (p. 6) y §1.5.2 (p. 27)"
tags: [abduction, causal, induction, conditional]
triggers_es: ["debe ser", "seguro es", "seguro que es", "tiene que ser", "la causa es", "se debe a", "eso explica", "por eso pasa", "claramente es", "es culpa de", "el problema es"]
triggers_en: ["must be", "it has to be", "surely it's", "the cause is", "it's due to", "that explains", "that's why it happens", "clearly it's", "it's the fault of", "the problem is"]
francisco_tools: [validez_proposicional]
priority: 1
---

## Propósito
La abducción adopta una hipótesis para explicar hechos observados a partir de una regla conocida: dado "si X entonces Y" y observado Y, se propone X (p. 52). Es útil y valiosa para la ciencia, pero formalmente inválida: otras causas pueden producir el mismo resultado (p. 53). El error frecuente en prompts es presentar la hipótesis como un hecho y pedir actuar sobre ella.

## Cuándo aplicar
- El usuario diagnostica una causa a partir de síntomas, logs o comportamientos.
- Se pide actuar (corregir, culpar, tratar) sobre la causa supuesta.
- Expresiones como "debe ser", "tiene que ser", "eso explica".

## Procedimiento
1. Escribe el esquema: regla (si causa X, entonces efectos Y), resultado observado (Y), hipótesis (X).
2. Formaliza como `x -> y`, `y` ⊢ `x` y llama a `validez_proposicional`: Francisco devolverá inválido (`afirmacion_del_consecuente`). Ese es el respaldo formal del hallazgo.
3. Enumera al menos dos causas alternativas que también producirían Y (p. 53).
4. Indica qué observación adicional distinguiría X de las alternativas (prueba que la hipótesis predice y las otras no).
5. Reescribe el prompt: la causa pasa a "hipótesis principal", se piden verificación y alternativas antes de la acción.

## Reglas
- Nunca presentes la conclusión abductiva como cierta; usa "hipótesis", "explicación más probable".
- No descartes la abducción: es el paso que genera hipótesis comprobables (p. 53, cita de Wirth sobre Peirce).
- Si la acción es costosa o riesgosa (salud, producción, acusar a alguien), exige verificación previa.

## Ejemplo
Entrada: "El servidor se cae todas las noches a las 2 a. m. y a esa hora corre el backup. Obviamente el backup es el culpable: escríbeme el script para desactivarlo."
Diagnóstico: regla implícita "si el backup satura el servidor, se cae durante el backup"; resultado: cae a las 2 a. m.; hipótesis: el backup es la causa. Abducción presentada como certeza; podría ser otro cron, rotación de logs o un pico de tráfico a esa hora.
Corrección: "El servidor cae cada noche a las 2 a. m.; a esa hora corre el backup (hipótesis principal). Antes de desactivarlo, dime qué otras tareas o eventos ocurren a esa hora, qué logs y métricas revisar para confirmar la causa, y solo si se confirma, cómo reprogramar el backup sin perder respaldo."

## Errores a evitar
- Confundir "explica los hechos" con "está probado".
- Quedarse con la primera explicación sin buscar alternativas.
- Pedir al LLM el veredicto de validez en lugar de a Francisco.