---
name: refutacion_por_analogia_logica
title_es: "Refutación por analogía lógica"
title_en: "Refutation by logical analogy"
description: "Muestra la invalidez de un argumento deductivo construyendo otro con la misma forma, premisas obviamente verdaderas y conclusión obviamente falsa; la invalidez la confirma Francisco."
category: argumentacion
source: "Bustamante, Lógica y argumentación, §1.6.8 (pp. 50-52)"
tags: [deduction, counterexample, argument, conditional, quantifier_existential]
triggers_es: ["eso es como decir que", "es como decir", "con el mismo argumento", "con esa lógica", "siguiendo esa lógica", "por esa regla", "entonces también", "por la misma razón"]
triggers_en: ["that's like saying", "it's like saying", "by the same argument", "by that logic", "following that logic", "by the same token", "then by the same reasoning"]
francisco_tools: [validez_proposicional, silogismo]
priority: 2
---

## Propósito
La validez deductiva depende de la forma, no del contenido (p. 51). Por eso, si otro argumento con exactamente la misma estructura tiene premisas evidentemente verdaderas y conclusión evidentemente falsa, esa estructura es inválida y el argumento original queda refutado (pp. 51-52). En PCE sirve para EXPLICAR al usuario por qué su razonamiento falla; el veredicto lo da Francisco.

## Cuándo aplicar
- El input contiene un razonamiento de pretensión deductiva sospechoso.
- Hay que explicar una invalidez a alguien que no maneja notación formal.
- El input usa "eso es como decir que…" (señal de que alguien ya intenta esta refutación).

## Procedimiento
1. Aísla premisas P1, P2… y conclusión C del argumento original.
2. Formalízalo y pide el veredicto: forma proposicional → `validez_proposicional`; forma categórica (todo/algún/ningún) → `silogismo`. Si es válido, NO construyas refutación.
3. Si es inválido, usa lo devuelto (`contraejemplo`, `forma` o `reglas_violadas`) para guiar el paralelo.
4. Construye el paralelo: sustituye cada término o proposición por otro de conocimiento común, conservando cuantificadores ("algún", "todo"), conectores y negaciones (Ej. 1.39, p. 51).
5. Comprueba que en el paralelo todas las premisas son obviamente verdaderas y la conclusión obviamente falsa.
6. Presenta: "Tu argumento tiene la misma forma que: [paralelo]. Ahí las premisas son verdaderas y la conclusión falsa, así que esa forma no garantiza la conclusión."

## Reglas
- Solo para argumentos deductivos; a una inducción no se le exige validez.
- Si cambias un solo conector o cuantificador, el paralelo no prueba nada.
- La refutación no demuestra que la conclusión original sea falsa; solo que no se sigue.
- Si las verdades del paralelo no son obvias para el usuario, elige otro.

## Ejemplo
Entrada: "Algunos de nuestros endpoints son lentos y algunos endpoints usan Redis. Entonces algún uso de Redis es lento: escribe el ticket pidiendo quitar Redis."
Diagnóstico: forma III-3 ("algún M es P; algún M es S; por tanto algún S es P"); `silogismo` devuelve `valido: false`, `modo: "III"`, `figura: 3`, `reglas_violadas: ["termino_medio_no_distribuido"]` (`S2`). Paralelo: "Algún animal vuela; algún animal es perro; por tanto algún perro vuela": premisas verdaderas, conclusión falsa.
Corrección: "Redacta un ticket para investigar la lentitud de los endpoints X, Y, Z. Incluye si cada uno usa Redis y mide su latencia con y sin caché antes de proponer quitarlo."

## Errores a evitar
- Construir un paralelo cuya conclusión no es claramente falsa.
- Refutar por analogía un argumento que Francisco declaró válido.
- Confundir esta técnica deductiva con el argumento por analogía (inductivo).