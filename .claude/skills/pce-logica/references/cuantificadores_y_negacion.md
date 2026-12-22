---
name: cuantificadores_y_negacion
title_es: "Cuantificadores, su negación y condiciones necesarias/suficientes"
title_en: "Quantifiers, their negation and necessary/sufficient conditions"
description: "Corrige lecturas erróneas de 'todos/algunos/ninguno' (p. ej. 'no todos' leído como 'ninguno') y las reduce a forma proposicional o silogística para verificarlas con Francisco"
category: logica_predicados
source: "Bustamante, Lógica y argumentación, §4.4-4.9 (pp. 181-209)"
tags: [quantifier_universal, quantifier_existential, quantifier_ambiguity, negation, necessary_sufficient, categorical_syllogism]
triggers_es: ["todos", "todo", "cada", "cualquier", "algún", "algunos", "existe", "hay", "ninguno", "nadie", "nada", "no todos", "todos no", "siempre", "nunca"]
triggers_en: ["all", "every", "each", "any", "some", "there is", "there exists", "none", "no one", "nobody", "not all", "all … not", "always", "never"]
francisco_tools: [equivalencia, silogismo, validez_proposicional]
priority: 1
---

## Propósito
Evitar errores de alcance y negación con cuantificadores. Como Francisco maneja lógica proposicional y silogismos, estos casos se reducen a una de esas formas siempre que sea posible (incluye §4.5-4.6 y §4.9: PU/PE/GU/GE).

## Cuándo aplicar
- El input niega, resume o invierte frases con "todos", "algunos" o "ninguno".
- Mezcla cuantificadores ("cada… algún…") o condiciones necesarias/suficientes entre propiedades ("todo X es Y").

## Procedimiento
1. Simboliza: "Todo P es Q" = `∀x(P(x)->Q(x))` (conectivo `->`); "Algún P es Q" = `∃x(P(x)&Q(x))` (conectivo `&`, Obs. 4.31, p. 195).
2. Niega (§4.7, pp. 196-198): `~∀xA ≡ ∃x~A` ("no todo" = "algún…no"); `~∃xA ≡ ∀x~A` ("no hay" = "ningún"); `~∀x(P->Q) ≡ ∃x(P&~Q)`.
3. Lee condiciones (§4.8, pp. 198-200): `∀x(P->Q)` dice que P es suficiente para Q y Q necesaria para P (≡`∀x(~Q->~P)`); "P no basta para Q" = `∃x(P&~Q)`.
4. Reduce para verificar con Francisco:
   - (a) premisas y conclusión A/E/I/O → `silogismo`;
   - (b) dominio finito ≤12 elementos → un átomo por elemento (`p1`, `p2`…), ∀ como `&`, ∃ como `|`, y usa `equivalencia` o `validez_proposicional`;
   - (c) particulariza en un individuo nombrado (PU, §4.9.1) y verifica proposicionalmente.
5. Si es ambigua ("todos los X no son Y"), etiqueta `quantifier_ambiguity` y pregunta al usuario.

## Reglas
- "No todos" ≠ "ninguno"; la negación de "algún P es Q" es "ningún P es Q" (p. 198).
- Orden importa: `∀x∃y` ("cada usuario, un token") ≠ `∃y∀x` ("un token común", Obs. 4.11, p. 187).
- ∀ distribuye sobre `&`, no sobre `|` (Ej. 4.22, p. 192).
- Un universal no garantiza existencia (p. 205). En PE usa un nombre nuevo; en GU generaliza solo desde un elemento arbitrario (§4.9).

## Ejemplo
Entrada: "La auditoría dice que no todos los tests pasaron. Redacta un correo diciendo que ningún test pasó y hay que reescribir la suite."
Reducción (dominio de 3 tests `p1`, `p2`, `p3`): `equivalencia(a="~(p1&p2&p3)", b="~p1&~p2&~p3")` → `equivalentes: false`, contraejemplo `{"p1":true,"p2":true,"p3":false}`.
Diagnóstico: "no todos pasaron" significa "al menos uno falló"; el correo exagera la auditoría.
Corrección: "Redacta un correo indicando que al menos un test falló y pide la lista de fallidos antes de decidir el alcance de la reescritura."

## Errores a evitar
- Negar un universal con "todos no" o simbolizar "algún P es Q" como `∃x(P->Q)`.
- Emitir veredicto sin reducción verificada (si no es reducible, usa `verificado_por: None`).