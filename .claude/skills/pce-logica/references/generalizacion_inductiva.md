---
name: generalizacion_inductiva
title_es: "Generalización inductiva: muestra, representatividad y presentación de resultados"
title_en: "Inductive generalization: sample size, representativeness and reporting of results"
description: "Evalúa conclusiones que extienden a toda una población lo observado en algunos casos o en una muestra; detecta generalización apresurada, muestra sesgada, conclusiones sin modular y estadísticas engañosas."
category: induccion
source: "Bustamante, Lógica y argumentación, §1.6.1 (pp. 37-40), §1.6.2-1.6.6 (pp. 40-47)"
tags: [induction, generalization, sample, statistics, math]
triggers_es: ["todos los", "ninguno de los", "siempre", "nunca", "la mayoría", "casi todos", "en promedio", "el promedio", "%", "por ciento", "encuesta", "muestra", "de cada", "en mi experiencia", "conozco a", "los usuarios", "la gente"]
triggers_en: ["all", "none of the", "always", "never", "most", "almost all", "on average", "the average", "%", "percent", "survey", "sample", "out of", "in my experience", "i know", "users", "people"]
francisco_tools: [dividir, multiplicar, evaluar_expresion]
priority: 1
---

## Propósito
La generalización inductiva extiende a toda una población lo observado en una muestra (p. 40). Su fuerza depende de tres preguntas (p. 43): ¿premisas verdaderas?, ¿tamaño adecuado?, ¿muestra representativa? Además, la conclusión debe ajustarse al alcance que los datos permiten.

## Cuándo aplicar
- El prompt generaliza a "todos", "los usuarios" o "la gente" desde pocos casos.
- Se basan decisiones o informes en porcentajes, promedios o encuestas parciales.

## Procedimiento
1. Separa muestra (observado) y población (destino). Recalcula proporciones con Francisco (`dividir`, `evaluar_expresion`), nunca a ojo.
2. Verdad de premisas: verifica el origen de los datos; sin fuente, márcalos como supuesto (p. 44).
3. Tamaño: una muestra mínima frente a la población indica generalización apresurada o insuficiente (pp. 44-45).
4. Representatividad: revisa si cubre la diversidad relevante (región, segmento, canal). Agrandar una muestra homogénea no corrige el sesgo (p. 45); en poblaciones muy homogéneas el tamaño pesa menos.
5. Alcance: una conclusión tajante ("el 75%", "ninguno fallará") se falsea más fácil que una modulada ("es razonable esperar que pocos…", pp. 39, 41-42). Exige moduladores.
6. Traduce cuantificadores vagos a rangos: "la mayor parte" >50%; "casi todos" ≥90% aprox. (p. 44).
7. Presentación: exige tamaño muestral, método de recolección y margen de error; desconfía del promedio solo con datos dispersos (Ej. 1.37, p. 47).

## Reglas
- No hay criterio único exacto de fuerza; justifica el juicio con las tres preguntas (p. 42).
- Un dato pertinente nuevo puede reforzar o debilitar la generalización (p. 40).
- Los cálculos vienen de Francisco; el LLM solo formaliza.

## Ejemplo
Entrada: "Pregunté a 8 clientes en Bogotá y 6 quieren app móvil. Escribe un informe diciendo que el 75% de nuestros clientes en el país quiere la app."
Diagnóstico: 6/8 = 0,75 (Francisco). Muestra de 8 (insuficiente), de una sola ciudad (sesgada) y conclusión tajante nacional: generalización apresurada y muestra sesgada.
Corrección: "Redacta un informe preliminar: en un sondeo informal a 8 clientes de Bogotá, 6 (75%) dijeron querer app móvil. Aclara que la muestra es pequeña y local, no estimación nacional, y propone encuestar por regiones."

## Errores a evitar
- Aceptar porcentajes sin conocer el tamaño de muestra.
- Creer que más casos del mismo subgrupo eliminan el sesgo.
- Reportar solo el promedio de distribuciones muy desiguales.