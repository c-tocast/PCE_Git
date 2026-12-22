---
name: tecnicas_de_demostracion_y_contraejemplo
title_es: "Técnicas de demostración y refutación por contraejemplo"
title_en: "Proof techniques and refutation by counterexample"
description: "Revisa peticiones que 'prueban' o generalizan algo: separa hipótesis y tesis, detecta pruebas del recíproco y refuta universales con un contraejemplo verificado"
category: logica_predicados
source: "Bustamante, Lógica y argumentación, §5.1 (pp. 223-235) y §4.8.3 (pp. 201-202)"
tags: [proof, counterexample, generalization, quantifier_universal, conditional, deduction]
triggers_es: ["demuestra", "prueba que", "siempre se cumple", "para todo", "en todos los casos", "lo comprobé con", "funciona para", "nunca falla", "es imposible que", "por contradicción", "por inducción"]
triggers_en: ["prove", "show that", "always holds", "for all", "for every", "in every case", "I checked", "it works for", "never fails", "by contradiction", "by induction"]
francisco_tools: [validez_proposicional, equivalencia, evaluar_expresion]
priority: 2
---

## Propósito
Evitar que el prompt pida "demostrar" algo falso o mal planteado. Identifica qué se quiere probar, elige la técnica adecuada y, si un universal es falso, lo refuta con un contraejemplo verificado.

## Cuándo aplicar
- El usuario pide demostrar una afirmación general, presenta casos favorables como prueba o confunde un enunciado con su recíproco.

## Procedimiento
1. Reescribe como "si H entonces T" (`h->t`), nombrando hipótesis y tesis (Def. 5.1, p. 223).
2. Verifica que no se pruebe el recíproco `t->h` (casos 1-3, pp. 225-226); `equivalencia(a="h->t", b="t->h")` devuelve `false`.
3. Elige técnica:
   - **directa**: cadena H ⇒ q1 ⇒ … ⇒ T (§5.1.2.1);
   - **contraposición**: probar `~t->~h` (`equivalencia` confirma `true`, §5.1.2.3);
   - **contradicción**: suponer `h&~t` y derivar `r&~r` (§5.1.2.4);
   - **inducción**: para enteros n ≥ n0, caso base y paso k ⇒ k+1 (§5.1.2.6).
4. Si el universal parece falso, busca un x0 que cumpla P y no Q para refutar `∀x(P->Q)` (§5.1.2.5, p. 233).
5. Verifica todo contraejemplo numérico con `evaluar_expresion`; el LLM no calcula.
6. Reescribe el prompt pidiendo la prueba con la técnica correcta o presentando la conjetura refutada/acotada.

## Reglas
- Casos favorables aumentan confianza pero no prueban un universal (inducción, p. 233); un contraejemplo sí lo refuta.
- Probar `h<->t` exige ambas direcciones (§3.4.7.2, p. 127).
- La negación de `h->t` es `h&~t` (base de reducción al absurdo, p. 231).
- "Es necesario que p si q" significa `q->p`, no "solo si q" (caso 3, p. 226).

## Ejemplo
Entrada: "Write a blog post proving that n^2 + n + 41 is prime for every natural n. I checked n = 0 to 10 and it always works."
Diagnóstico: 11 casos no prueban un universal. Para n=40, `evaluar_expresion("40**2 + 40 + 41")` = 1681 y `evaluar_expresion("41*41")` = 1681: número compuesto, contraejemplo que refuta la afirmación.
Corrección: "Write a blog post on n^2 + n + 41: show primes for small n, present n = 40 (1681 = 41·41) as counterexample, and explain why checking cases is not a proof."

## Errores a evitar
- Aceptar "lo comprobé en N casos" como prueba o demostrar `t->h` en vez de `h->t`.
- Dar un contraejemplo sin verificar P y ~Q.
- Aplicar inducción fuera de enteros o sin caso base.