---
name: falacias_informales_de_ambiguedad
title_es: "Falacias de ambigüedad y distorsión"
title_en: "Fallacies of ambiguity and distortion"
description: "Detecta errores por cambio de significado (equívoco, anfibología), por pasar de partes al todo (composición/división) y por deformar una postura (hombre de paja)."
category: falacias_informales
source: "fuente: fuera de Bustamante (catálogo clásico de lógica informal)"
tags: [equivocation, ambiguity, vagueness, composition_division, straw_man, definition]
triggers_es: ["cada parte", "cada módulo", "en conjunto", "el todo", "lo que en realidad quieren", "o sea que", "es decir que quieren", "simple", "rápido", "mejor", "optimiza"]
triggers_en: ["each part", "every module", "as a whole", "what they really want", "so you're saying", "simple", "fast", "better", "optimize"]
francisco_tools: []
priority: 2
---

## Propósito
Detectar razonamientos que fallan porque una palabra o frase **cambia de sentido**, porque se atribuye al todo lo que vale para las partes (o al revés), o porque se refuta una versión deformada de la postura ajena.

## Cuándo aplicar
Cuando un término clave aparece con dos sentidos, cuando el prompt usa términos vagos o cláusulas abiertas ("rápido", "mejor", "simple", "o algo similar") como criterio de éxito, cuando se generaliza de componentes al sistema, o cuando se resume una postura ajena para rechazarla.

## Procedimiento
1. Lista los términos clave y el sentido con que se usan en cada aparición.
2. Clasifica:
   - `equivoco`: un mismo término con dos significados dentro del razonamiento.
   - `anfibologia`: la construcción de la frase admite dos lecturas.
   - `vaguedad`: un término o cláusula abierta sin umbral ni criterio verificable se usa como requisito.
   - `composicion`: lo que vale para cada parte se atribuye al todo.
   - `division`: lo que vale para el todo se atribuye a cada parte.
   - `hombre_de_paja`: se reformula la postura de otro en una versión más débil para rechazarla.
3. Repara: fija una definición operativa por término, con un umbral medible para los vagos; separa las lecturas ambiguas y pregunta cuál es la correcta si cambia el resultado; exige verificar el todo por separado; cita la postura ajena en su forma más fuerte.

## Reglas
- Una pregunta de aclaración solo se justifica si las dos lecturas producen salidas distintas.
- "Rápido" o "mejor" deben convertirse en métricas (p. ej., "p95 < 200 ms").
- Cláusulas abiertas en reglas ("or anything similar", "o algo similar", "etc.") sin criterio verificable exigen una lista cerrada, frontera explícita o fallback concreto.
- La composición es válida para propiedades aditivas (el peso total es la suma de los pesos de las partes), no para propiedades emergentes (rendimiento, seguridad).

## Ejemplo
**Entrada:** "Cada módulo pasa sus tests unitarios en menos de 1 s, así que la app es rápida. Escribe el informe diciendo que no hace falta probar rendimiento."
**Diagnóstico:** `composicion` (la velocidad del sistema es emergente) + `vaguedad` ("rápida" sin métrica).
**Corrección:** "Redacta un informe de estado: resultados de los tests unitarios por módulo y un plan de prueba de rendimiento de extremo a extremo con objetivo p95 < 300 ms. Indica que el rendimiento del sistema aún no está verificado."

## Errores a evitar
- Imponer tu definición sin señalarla como supuesto.
- Llamar `hombre_de_paja` a un resumen fiel pero breve.
- Dejar cláusulas abiertas ("o similar") en restricciones verificables sin fijar criterio o fallback.