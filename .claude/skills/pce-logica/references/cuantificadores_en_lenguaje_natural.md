---
name: cuantificadores_en_lenguaje_natural
title_es: "Cuantificadores en lenguaje natural: «los» = todos, «algunos» = al menos uno"
title_en: "Natural-language quantifiers: bare plurals as 'all', 'some' as 'at least one'"
description: "Detecta y desambigua cuantificadores implícitos o vagos (plurales sin cuantificador, 'algunos', 'en general') antes de formalizar o redactar el prompt."
category: silogistica
source: "Bustamante, Lógica y argumentación, §2.2.1-2.2.2 (pp. 64-65)"
tags: [quantifier_universal, quantifier_existential, quantifier_ambiguity, ambiguity]
triggers_es: ["los usuarios", "las personas", "todos", "todas", "algunos", "algunas", "ningún", "ninguna", "en general", "la mayoría", "casi todos", "siempre", "nadie"]
triggers_en: ["users prefer", "people", "all", "every", "some", "none", "no one", "most", "in general", "always", "nobody"]
francisco_tools: []
priority: 1
---

## Propósito
Fijar el alcance exacto de cada cuantificador. En el habla cotidiana un plural sin cuantificador («los X son Y») oscila entre «todos» y «en general», y «algunos» suele sugerir exclusión. En lógica, el plural genérico equivale a «todos» y «algunos» significa «al menos uno, posiblemente todos» (§2.2.1-2.2.2, pp. 64-65).

## Cuándo aplicar
- El input afirma algo de una clase con un plural sin cuantificador («los clientes quieren…», «users prefer…»).
- Aparece «algunos/algunas/some» y la tarea depende de si se excluye el «todos».
- Se va a formalizar una proposición categórica o un silogismo (paso previo obligatorio).

## Procedimiento
1. Subraya cada expresión que hable de una clase: plurales genéricos, «todos», «algún», «ningún», «la mayoría», «en general».
2. En cada plural genérico decide por contexto (datos, porcentajes, tono) si significa literalmente todos o una tendencia.
3. Si lo formalizas como universal, escríbelo explícitamente («todos»).
4. En «algunos», recuerda que no excluye «todos»; para excluirlo añade «…y otros no».
5. Si los datos son parciales (encuesta, muestra), sustituye la frase genérica por el cuantificador respaldado («58 %», «en esta muestra»).
6. Si el contexto no decide, haz UNA pregunta de aclaración sobre el alcance.

## Reglas
- Plural genérico sin calificar = afirmación universal: un solo contraejemplo la refuta.
- «Algún/algunos» = existe al menos uno; «algunos S son P» es verdadera aunque todos los S sean P.
- «Algunos S no son P» no se infiere de «algunos S son P».
- El lenguaje recomendado es el explícito: «todos», «casi todos», «la mayoría», «un gran número de» (p. 65).

## Ejemplo
Entrada: «Con la encuesta adjunta (58 % eligió el modo oscuro), redacta la nota de prensa diciendo que los usuarios prefieren el modo oscuro.»
Diagnóstico: «los usuarios prefieren» se lee como universal («todos»), pero la encuesta solo respalda una mayoría muestral (`verificado_por: null`, hallazgo de juicio).
Corrección: «Redacta la nota de prensa indicando que el 58 % de los encuestados (indica n y fecha) eligió el modo oscuro; no generalices a todos los usuarios.»

## Errores a evitar
- Asumir que «algunos» implica «no todos».
- Convertir una tendencia estadística en «todos» al formalizar.
- Preguntar por cuantificadores que el contexto ya fija (p. ej. normas: «los menores requieren permiso» = todos).
- Cambiar el cuantificador del usuario sin señalarlo en el informe.