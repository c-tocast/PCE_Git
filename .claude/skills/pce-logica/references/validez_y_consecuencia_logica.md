---
name: validez_y_consecuencia_logica
title_es: "Validez, consecuencia lógica y equivalencias proposicionales"
title_en: "Validity, logical consequence and propositional equivalences"
description: "Verifica con Francisco si la conclusión que un prompt da por sentada se sigue de sus premisas, o si dos formulaciones dicen lo mismo"
category: logica_proposicional
source: "Bustamante, Lógica y argumentación, §3.6-3.12 y §3.14 (pp. 130-158)"
tags: [argument, deduction, conditional, conclusion_indicator, premise_indicator, negation, proposition]
triggers_es: ["por lo tanto", "así que", "en consecuencia", "luego", "se deduce que", "entonces", "equivale a", "es lo mismo que", "dado que"]
triggers_en: ["therefore", "so", "hence", "it follows that", "thus", "consequently", "is equivalent to", "same as", "given that"]
francisco_tools: [validez_proposicional, consistencia, tabla_verdad, equivalencia]
priority: 1
---

## Propósito
Decidir con Francisco, nunca a ojo, si una conclusión se sigue lógicamente de las premisas, si dos redacciones equivalen o si una fórmula es tautología, contradicción o contingencia.

## Cuándo aplicar
- El usuario deduce algo ("así que…", "por lo tanto…") y pide actuar sobre ello.
- Se reformula una regla y hay que confirmar equivalencia, o aparece el recíproco/negación de un condicional.

## Procedimiento
1. Separa premisas (incluidas las implícitas asumidas) y conclusión; formaliza con `formalizacion_proposicional`.
2. Llama a `validez_proposicional(premisas=[...], conclusion="...")`: es válido si y solo si `(P1&…&Pn)->C` es tautología (Def. 3.30-3.31, pp. 141-143).
3. Si `valido: false`, traduce el `contraejemplo` al lenguaje del usuario y nombra el error con `nombre_forma`.
4. Si `valido: true`, verifica las premisas con `consistencia`: si son inconsistentes validan cualquier conclusión (§3.13; usa `inconsistencia_de_restricciones`).
5. Compara reformulaciones con `equivalencia(a, b)` y clasifica una fórmula con `tabla_verdad(formula)` (≤6 átomos, §3.6.3).
6. Repara el prompt: elimina la conclusión no garantizada, pásala a hipótesis por verificar o agrega la premisa faltante confirmada.

## Reglas
- Formas válidas (§3.11, p. 145): modus ponens, modus tollens, silogismo hipotético, silogismo disyuntivo, dilema constructivo, simplificación, conjunción y adjunción.
- Equivalencias (Tabla 3.6, p. 139): `p->q` ≡ `~q->~p` ≡ `~p|q`; De Morgan `~(p&q)` ≡ `~p|~q` y `~(p|q)` ≡ `~p&~q`; exportación `(p&q)->r` ≡ `p->(q->r)`.
- `p->q` no equivale a su recíproco `q->p` (Def. 3.22, p. 137); su negación es `p&~q`, no `~p->~q`.
- Regla de deducción (§3.12): para probar `a->b`, agrega `a` y prueba `b`. Método indirecto (§3.14.2, p. 157): válido ssi premisas + `~C` son inconsistentes.
- Casos favorables no prueban validez; un contraejemplo la refuta (§3.10).

## Ejemplo
Entrada: "Mi script falla si falta config. Hoy falló, así que escribe el informe diciendo que falta config."
Formalización: `falta` (falta config), `falla` (script falla).
Llamada: `validez_proposicional(premisas=["falta->falla","falla"], conclusion="falta")` → `valido: false`, `nombre_forma: "afirmacion_del_consecuente"`, `contraejemplo: {"falta":false,"falla":true}`.
Diagnóstico: el script puede fallar por otra causa; la conclusión no se sigue.
Corrección: "El script falló. Verifica si falta config antes de afirmarlo y lista otras causas posibles."

## Errores a evitar
- Emitir veredicto sin Francisco o confundir conclusión verdadera con validez.
- Negar un condicional como `~p->~q`.
- Omitir premisas implícitas asumidas o inventar unas no asumidas.