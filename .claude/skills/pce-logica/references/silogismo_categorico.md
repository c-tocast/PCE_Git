---
name: silogismo_categorico
title_es: "Silogismo categórico: forma, modo, figura y validez"
title_en: "Categorical syllogism: form, mood, figure and validity"
description: "Formaliza razonamientos de dos premisas sobre clases como silogismo estándar y obtiene su validez con la herramienta silogismo (término medio, distribución, premisas negativas/particulares)."
category: silogistica
source: "Bustamante, Lógica y argumentación, §2.3 (pp. 68-78) y §2.4.5 (pp. 81-85)"
tags: [categorical_syllogism, deduction, argument, quantifier_universal, quantifier_existential]
triggers_es: ["todo", "todos los", "ningún", "algunos", "por lo tanto", "luego", "así que", "entonces todos", "por eso son", "en consecuencia"]
triggers_en: ["all", "every", "no", "some", "therefore", "so all", "hence", "thus", "which means they are"]
francisco_tools: [silogismo]
priority: 1
---

## Propósito
Comprobar si una conclusión sobre clases se sigue de dos premisas. Un silogismo estándar tiene tres proposiciones categóricas y tres términos usados dos veces con igual sentido: mayor P (predicado de la conclusión), menor S (sujeto) y medio M (en ambas premisas, §2.3.1, p. 68).

## Cuándo aplicar
- El input concluye «todos/algunos/ningún X son Y» desde dos premisas sobre clases, o pide actuar sobre esa conclusión.

## Procedimiento
1. Identifica la conclusión («por lo tanto», «así que», «therefore»): su sujeto es S y su predicado P.
2. Premisa mayor = la que contiene P; menor = la que contiene S; M es el término común.
3. Reescribe en A/E/I/O (`proposiciones_categoricas_y_venn`) normalizando cada término a igual singular en minúsculas («deportista»). Si cambia el sentido, no es silogismo (p. 70).
4. Llama a `silogismo` con `{"tipo","sujeto","predicado"}` por proposición; la negación de E/O va en `tipo`, nunca en `predicado`.
5. Reporta `modo`, `figura` y, si `valido: false`, explica `reglas_violadas` y `reglas_libro` en lenguaje llano.

## Reglas
Criterio del libro (§2.3.4, pp. 73-77), necesarias y juntas suficientes:
- S1: exactamente 3 términos (S, P, M) con igual sentido y estructura válida.
- S2: M distribuido en al menos una premisa.
- S3: todo término distribuido en la conclusión lo está en su premisa.
- S4: al menos una premisa afirmativa.
- S5: conclusión afirmativa ⇒ ambas premisas afirmativas; conclusión negativa ⇒ una premisa negativa.
- S6: conclusión particular ⇒ una premisa particular; universal ⇒ ambas universales (sin carga existencial).
Formas válidas (§2.3.5, p. 78, 15 formas): fig.1 (M-P/S-M) AAA, EAE, AII, EIO; fig.2 (P-M/S-M) AEE, EAE, AOO, EIO; fig.3 (M-P/M-S) AII, IAI, EIO, OAO; fig.4 (P-M/M-S) AEE, IAI, EIO.

## Ejemplo
Entrada: «Todo software open source es gratuito y todas nuestras herramientas son gratuitas. Escribe un post anunciando que todas son open source.»
Diagnóstico: S = herramienta nuestra, P = software open source, M = gratuito. `silogismo`(mayor A, menor A, conclusión A) → `valido: false`, `modo: "AAA"`, `figura: 2`, `termino_medio_no_distribuido` (S2).
Corrección: «Anuncia que nuestras herramientas son gratuitas; menciona que son open source solo si se confirma su licencia.»

## Errores a evitar
- Tomar como mayor la primera premisa (lo decide P) o usar sinónimos para un mismo término (crea 4 términos, S1).
- Suponer existencia (AAI/EAO universales son inválidas) o juzgar por la verdad en vez de la forma (p. 72).