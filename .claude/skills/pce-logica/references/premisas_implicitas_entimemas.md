---
name: premisas_implicitas_entimemas
title_es: "Premisas implícitas (entimemas)"
title_en: "Implicit premises (enthymemes)"
description: "Detecta el supuesto no dicho que conecta las razones del usuario con lo que pide o concluye, lo hace explícito y decide si es aceptable o debe confirmarse."
category: argumentacion
source: "Bustamante, Lógica y argumentación, §1.4.2 (p. 14); ejemplos en §1.4.5 (pp. 21-22) y §1.5.2 (p. 27)"
tags: [implicit_premise, argument, premise_indicator, conclusion_indicator]
triggers_es: ["porque", "puesto que", "ya que", "dado que", "así que", "por eso", "es lógico que", "obviamente", "claramente", "como es sabido", "se sobreentiende", "evidentemente"]
triggers_en: ["because", "since", "given that", "so", "that's why", "it's logical that", "obviously", "clearly", "as everyone knows", "it goes without saying", "of course"]
francisco_tools: [validez_proposicional]
priority: 1
---

## Propósito
Muchos argumentos omiten una premisa que el autor da por sabida; el libro las llama premisas implícitas: forman parte del razonamiento sin enunciarse, porque se espera que el receptor las sobrentienda (p. 14). Explicitarlas es necesario para juzgar la validez (deducción) o la fuerza (inducción). En prompts, el supuesto oculto suele ser justo lo que el modelo necesita saber, o lo que está mal.

## Cuándo aplicar
- La conclusión o la petición no se sigue de las razones dadas sin un "puente".
- Aparece "porque/ya que" seguido de una sola razón particular.
- Expresiones como "es lógico que", "obviamente" anuncian que algo se da por supuesto (p. 4).
- Falta incluso la conclusión, pero se infiere con facilidad (Ej. 1.24, p. 22).

## Procedimiento
1. Separa conclusión y premisas explícitas (usa `estructura_argumento_e_indicadores`).
2. Busca la brecha: ¿qué afirmación general o qué hecho haría que la conclusión se siga? Formúlala lo más modesta posible.
3. Prueba el puente: si el argumento pretende ser deductivo, formaliza premisas (explícitas + implícita) y conclusión y pide a Francisco `validez_proposicional`. Si resulta válido solo con el puente, el puente es la premisa implícita.
4. Evalúa el puente: ¿es verdadero o al menos compartido por el usuario? Recuerda que lo obvio para el autor puede no serlo para el receptor (p. 14).
5. Si es dudoso o polémico, conviértelo en pregunta de aclaración o en supuesto explícito del prompt reparado, marcado "(implícito)".

## Reglas
- Atribuye al usuario el supuesto más razonable que cierre la brecha, no uno absurdo.
- Una premisa implícita falsa hace que el argumento no convenza aunque sea válido (p. 43).
- No inventes puentes para textos que no son argumentos.

## Ejemplo
Entrada: "Usa MongoDB para el proyecto, porque vamos a tener muchos usuarios."
Diagnóstico: razón explícita: habrá muchos usuarios. Conclusión: usar MongoDB. Puente implícito: "las bases relacionales no soportan muchos usuarios" o "solo una BD NoSQL escala". Ese supuesto es discutible y es lo que realmente decide la tarea.
Corrección: "Recomienda una base de datos para un proyecto con alto número de usuarios concurrentes (indica volumen estimado). Mi supuesto (implícito, por verificar): una BD NoSQL escala mejor que una relacional para este caso. Compara MongoDB con al menos una opción relacional según ese criterio."

## Errores a evitar
- Añadir varias premisas cuando basta una.
- Tratar el puente como verdad solo porque hace válido el argumento.
- Olvidar que también la conclusión puede estar implícita.