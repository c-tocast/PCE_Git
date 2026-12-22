---
name: condicional_no_es_argumento
title_es: "Un condicional no es un razonamiento"
title_en: "A conditional is not an argument"
description: "Evita leer un 'si… entonces' como si afirmara su antecedente o su consecuente; distingue condicional de argumento con 'porque' y reconstruye el uso del condicional absurdo para rechazar una afirmación."
category: argumentacion
source: "Bustamante, Lógica y argumentación, §1.3.1 (pp. 8-9), §1.4.3 (pp. 15-16), Ej. 1.25 (p. 22)"
tags: [conditional, argument, implicit_premise, proposition]
triggers_es: ["si … entonces", "si", "en caso de que", "siempre que", "cuando", "solo si", "a menos que", "entonces yo soy"]
triggers_en: ["if … then", "if", "in case", "whenever", "when", "only if", "unless", "then i'm"]
francisco_tools: [validez_proposicional]
priority: 2
---

## Propósito
"Si p entonces q" hace UNA sola afirmación: que q depende de p. No afirma p ni afirma q, por eso por sí solo no es un razonamiento, que exige al menos una premisa y una conclusión (§1.4.3, p. 15). Confundirlos lleva a tratar condiciones de un prompt como hechos o como conclusiones ya probadas.

## Cuándo aplicar
- El prompt contiene reglas condicionales ("si el usuario es admin, entonces…").
- El sistema o el usuario parece dar por hecho el antecedente o el consecuente.
- Un condicional evidentemente absurdo se usa para negar algo ("si eso funciona, yo soy astronauta").

## Procedimiento
1. Aísla el condicional y escribe: antecedente p, consecuente q.
2. Comprueba si el texto, además, AFIRMA p o NIEGA q en otra frase. Si no, trátalo como regla condicional, no como hecho ni como argumento.
3. Compara con la versión con "porque": "q porque p" sí es argumento (afirma p y q, y que p apoya q), a menudo con una premisa general implícita (Ej. 1.25, p. 22).
4. Condicional de rechazo: si q es obviamente falso, reconstruye el argumento completo: premisa "si p entonces q", premisa implícita "no q", conclusión implícita "no p" (Ej. 1.13, p. 15). Verifícalo con `validez_proposicional` (Francisco devolverá `modus_tollens`).
5. En el prompt reparado, escribe las reglas condicionales como reglas y los hechos como hechos, por separado.

## Reglas
- Nunca extraigas p ni q como afirmaciones a partir de "si p entonces q" solo.
- Antecedente ≠ premisa y consecuente ≠ conclusión.
- La validez del condicional de rechazo la decide Francisco, no el LLM.

## Ejemplo
Entrada: "Si el cliente pagó la suscripción premium, entonces tiene acceso al módulo de reportes. Redacta el correo felicitándolo por su acceso a reportes."
Diagnóstico: el condicional no afirma que el cliente haya pagado; la tarea asume el consecuente como hecho sin dato que lo respalde.
Corrección: "Regla: si un cliente pagó premium, entonces tiene acceso a reportes. Dato que falta: ¿este cliente pagó? Si consta el pago, redacta el correo de bienvenida al módulo de reportes; si no consta, no afirmes que tiene acceso y pide confirmarlo."

## Errores a evitar
- Ver dos afirmaciones donde solo hay una relación de dependencia.
- Confundir "si p entonces q" con "p porque q" o "q porque p".
- Olvidar las premisas implícitas del condicional de rechazo.