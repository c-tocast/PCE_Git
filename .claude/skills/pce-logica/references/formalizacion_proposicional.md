---
name: formalizacion_proposicional
title_es: "Formalización proposicional de instrucciones y enunciados"
title_en: "Propositional formalization of instructions and statements"
description: "Traduce frases de un prompt a átomos con glosario y fórmulas ASCII (~ & | -> <->) listas para Francisco; úsala antes de cualquier verificación lógica"
category: logica_proposicional
source: "Bustamante, Lógica y argumentación, §3.2-3.5 (pp. 117-130)"
tags: [proposition, conditional, biconditional, necessary_sufficient, negation, ambiguity, constraints]
triggers_es: ["si … entonces", "solo si", "sólo si", "a menos que", "salvo que", "siempre que", "ni … ni", "pero", "aunque", "o … o", "si y solo si", "es necesario", "es suficiente", "no es cierto que"]
triggers_en: ["if … then", "only if", "unless", "provided that", "whenever", "neither … nor", "but", "although", "either … or", "if and only if", "necessary for", "sufficient for", "it is not the case that"]
francisco_tools: [equivalencia, verificar_reglas]
priority: 1
---

## Propósito
Traducir afirmaciones e instrucciones a fórmulas ASCII con glosario de átomos. Las demás skills dependen de esta traducción para obtener veredictos fiables de Francisco.

## Cuándo aplicar
Antes de llamar a `validez_proposicional`, `consistencia`, `verificar_reglas`, `equivalencia` o `tabla_verdad`, y ante condicionales, negaciones o disyunciones (§3.4).

## Procedimiento
1. Divide en proposiciones atómicas declarativas afirmativas (p. 129); convierte órdenes ("usa viñetas") en hechos sobre la salida.
2. Nombra átomos `snake_case` (`[a-z][a-z0-9_]*`) con glosario `atomo: frase`, siempre iguales para la misma idea (`~atomo` para negar).
3. Agrupa subfórmulas binarias con paréntesis (`~ > & > | > -> > <->`, Obs. 3.5, p. 119).
4. Para `verificar_reglas`, separa cada regla condicional en `{condicion, efecto}` (`condicion: ""` si es incondicional) y agrega `supuestos` de incompatibilidad evidentes (p. ej. `tono_firme->~tono_amigable`).
5. Ante dos lecturas, compáralas con `equivalencia(a, b)`; si difieren, pregunta al usuario.
6. Límites: ≤12 átomos y ≤500 caracteres en `validez_proposicional`/`consistencia`/`equivalencia`; hasta 20 átomos y 2000 caracteres totales (≤500 por fórmula) en `verificar_reglas`.

Tabla (ES/EN ⇒ ASCII):
- no p / not p ⇒ `~p`; ni p ni q / neither…nor ⇒ `~p&~q`; no ambos / not both ⇒ `~(p&q)`
- p y q, pero, aunque / and, but, although ⇒ `p&q`
- p o q / or ⇒ `p|q`; o p o q (exclusiva) / either…not both ⇒ `(p|q)&~(p&q)`
- si p, q; q siempre que p / if p then q; provided that p ⇒ `p->q`
- p solo si q; q necesario para p; p suficiente para q / p only if q ⇒ `p->q`
- p a menos que q / p unless q ⇒ `~q->p` (≡`p|q`); no p a menos que q ⇒ `p->q`
- p si y solo si q / iff ⇒ `p<->q`

## Reglas
- "Solo si" introduce el consecuente (necesaria): "p solo si q" es `p->q`, no `q->p` (p. 123).
- "O" es inclusiva salvo indicación expresa (p. 122); "pero"/"aunque" son conjunción (§3.4.3).
- Agrupación importa: `p&(q|r)` ≠ `(p&q)|r` (Ej. 3.10, p. 128). `->` asocia a la derecha.
- Un condicional no afirma p ni q; solo descarta `p&~q` (p. 124).

## Ejemplo
Entrada: "Genera PDF solo si el cliente pide; si es AMBER, tono firme."
Glosario: `pdf`, `pide`, `amber`, `firme`, `amigable`. Reglas: `pdf->pide`; `{condicion:"amber", efecto:"firme"}`; supuesto `firme->~amigable`.
Diagnóstico: `equivalencia("pdf->pide", "pide->pdf")` → `false`; `verificar_reglas` valida las condicionales sin solapamiento.
Corrección: "Si pide factura, genera PDF; si no, no. Si AMBER, tono firme."

## Errores a evitar
- Invertir "solo si", "necesario" o "a menos que".
- Negar dentro del átomo (`no_envia`) o crear átomos incompletos ("q = alemán").
- Superar 500 caracteres en una fórmula o usar `consistencia` para reglas `{condicion, efecto}`.