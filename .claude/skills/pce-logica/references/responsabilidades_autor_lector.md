---
name: responsabilidades_autor_lector
title_es: "Responsabilidades del autor y del lector de un texto argumentativo"
title_en: "Author and reader responsibilities in argumentative text"
description: "Base para parafrasear la intención del usuario: el lector debe entender los términos y reconstruir opinión y razones; el autor debe respaldar con fuentes. Úsala antes de la paráfrasis."
category: argumentacion
source: "Bustamante, Lógica y argumentación, §1.4.4 (pp. 18-19); §1.4.1 (pp. 16-17, texto argumentativo vs. no argumentativo)"
tags: [argument, ambiguity, vagueness, definition, authority]
triggers_es: ["según", "está demostrado", "los estudios dicen", "las cifras muestran", "todo el mundo sabe", "obviamente", "es decir", "o sea", "me refiero a", "lo que quiero decir"]
triggers_en: ["according to", "studies show", "it is proven", "the data shows", "everyone knows", "obviously", "i mean", "that is", "what i mean is", "in other words"]
francisco_tools: []
priority: 1
---

## Propósito
Reparar un prompt exige primero entenderlo. El libro reparte el trabajo: el autor debe sostener sus afirmaciones (p. ej. citando fuentes verificables) y el lector debe conocer el sentido de cada término en su contexto y luego reconstruir qué opina el autor y con qué razones (§1.4.4, pp. 18-19). PCE actúa como ese lector antes de proponer la paráfrasis.

## Cuándo aplicar
- Antes de generar la paráfrasis de intención que el usuario confirmará.
- Cuando el input usa siglas, jerga o términos técnicos sin definir.
- Cuando el input cita "estudios", "cifras" o "expertos" sin decir cuáles.

## Procedimiento
1. Fase de vocabulario y huecos operativos: lista términos, siglas o reglas cuyo sentido sea ambiguo y los fallbacks faltantes (p. ej. qué hacer si falta el nombre del destinatario). Si cambian la tarea, agrupa hasta 3–4 subpreguntas concretas numeradas en una sola ronda.
2. Decide si el input es argumentativo (defiende una opinión con razones) o no (describe, narra, explica, solo pide). No inventes un argumento donde no lo hay (pp. 16, 19).
3. Si es argumentativo, responde: ¿qué sostiene el usuario?, ¿en qué se apoya?, ¿son creíbles esos apoyos?, ¿bastan para la conclusión?
4. Marca cada dato que el usuario presenta sin fuente como "no respaldado"; pide la fuente o tradúcelo en una instrucción de verificación.
5. Redacta la paráfrasis en tus palabras, separando: objetivo, datos aportados, supuestos y dudas abiertas.

## Reglas
- No completes significados por tu cuenta cuando hay dos lecturas razonables: pregunta.
- La paráfrasis no añade opiniones ni corrige todavía; solo hace explícito lo que el usuario quiso decir.
- Una afirmación sin fuente no es falsa por eso, pero pierde fuerza; trátala como supuesto.

## Ejemplo
Entrada: "Los estudios muestran que el 80% de los churn vienen del onboarding, así que reescribe el flujo de bienvenida de la app."
Diagnóstico: "churn" y "onboarding" son jerga aceptable, pero la cifra se atribuye a "los estudios" sin identificarlos; la tarea entera depende de ese dato no respaldado.
Corrección (paráfrasis + prompt): "Objetivo: reducir abandonos rediseñando el flujo de bienvenida. Supuesto del usuario (sin fuente): ~80% de los abandonos ocurren en esa etapa. Tarea: propone el rediseño e indica qué métricas de la propia app confirmarían ese supuesto antes de implementarlo."

## Errores a evitar
- Parafrasear sin haber resuelto un término clave ambiguo.
- Tratar un texto descriptivo o una simple petición como si fuera un argumento.
- Aceptar "según los expertos" como premisa verificada.
- Mezclar en la paráfrasis tus propias objeciones con la intención del usuario.