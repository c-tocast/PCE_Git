---
name: frases_y_proposiciones
title_es: "Frases y proposiciones: separar afirmaciones de preguntas y órdenes"
title_en: "Sentences and propositions: separating claims from questions and commands"
description: "Clasifica cada frase del input (declarativa, interrogativa, imperativa, exclamativa) y descompone proposiciones compuestas para saber qué se afirma, qué se pide y qué se pregunta."
category: argumentacion
source: "Bustamante, Lógica y argumentación, §1.3 y §1.3.1 (pp. 7-9); §1.4.5 (p. 21, preguntas retóricas)"
tags: [proposition, question_or_command, conditional, negation]
triggers_es: ["¿", "?", "por favor", "necesito que", "quiero que", "dime", "explica", "ojalá", "pero", "sin embargo", "no obstante", "o bien", "si … entonces", "acaso no", "no será"]
triggers_en: ["?", "please", "i need you to", "i want you to", "tell me", "explain", "i wish", "but", "however", "either", "if … then", "isn't it", "wouldn't it be"]
francisco_tools: []
priority: 1
---

## Propósito
Antes de evaluar un prompt hay que saber qué partes AFIRMAN algo (pueden ser verdaderas o falsas), cuáles PIDEN una acción y cuáles PREGUNTAN. Solo las primeras son proposiciones y pueden servir de premisas o restricciones verificables (§1.3, p. 7).

## Cuándo aplicar
- Siempre, como primer paso del análisis de cualquier input.
- Cuando el prompt mezcla datos, supuestos, tareas y preguntas en un mismo párrafo.
- Cuando hay conectores "y", "o", "pero", "si… entonces" que unen varias ideas.

## Procedimiento
1. Divide el input en frases y etiqueta cada una: declarativa, interrogativa, imperativa o exclamativa/desiderativa.
2. Marca como proposición solo lo que tiene valor de verdad, aunque hoy no se sepa cuál es.
3. Revisa preguntas retóricas ("¿acaso no es obvio que…?"): según el tono, equivalen a una afirmación; reescríbelas como tal (p. 21).
4. Descompón proposiciones compuestas y anota el conector:
   - "y"/"pero": afirman ambas partes ("pero" añade contraste sin alterar valor de verdad).
   - "o": afirma que al menos una se cumple, no ambas por separado.
   - "si… entonces": solo afirma dependencia, no el antecedente ni el consecuente (p. 9).
5. Unifica frases que expresan la misma proposición (voz activa/pasiva, otro idioma) para no duplicar restricciones (p. 8).
6. Separa tres listas: afirmaciones, órdenes/tareas y preguntas.

## Reglas
- Una orden o una pregunta no es verdadera ni falsa: no la uses como premisa.
- Que una afirmación sea dudosa o controvertida no le quita el carácter de proposición.
- No conviertas una disyunción en dos afirmaciones independientes.

## Ejemplo
Entrada: "Mi API responde en 2 s o menos y los usuarios se quejan. ¿No será culpa de la base de datos? Optimízala ya."
Diagnóstico: hay dos proposiciones unidas por "y" (latencia ≤ 2 s; hay quejas), una pregunta retórica que en realidad afirma una hipótesis no probada (la BD es la culpable) y una orden que depende de esa hipótesis.
Corrección: "Datos: latencia ≤ 2 s y quejas de lentitud. Hipótesis sin verificar: cuello de botella en la BD. Tarea: primero indica cómo comprobar esa hipótesis; solo si se confirma, propone optimizaciones."

## Errores a evitar
- Tratar la pregunta retórica como pregunta real o, al revés, ignorar la afirmación que esconde.
- Leer "A o B" como "A y B".
- Leer "si A entonces B" como si afirmara A.
- Contar dos veces la misma restricción escrita con palabras distintas.