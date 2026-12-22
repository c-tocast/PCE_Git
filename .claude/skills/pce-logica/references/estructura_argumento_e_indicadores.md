---
name: estructura_argumento_e_indicadores
title_es: "Estructura del argumento: indicadores, numeración y diagrama de dependencias"
title_en: "Argument structure: indicators, numbering and dependency diagram"
description: "Identifica premisas y conclusión(es) con ayuda de indicadores léxicos ES/EN, numera cada proposición y diagrama qué apoya a qué, incluidas conclusiones intermedias."
category: argumentacion
source: "Bustamante, Lógica y argumentación, §1.4.1 (pp. 9-13, 16-17), §1.4.5 (pp. 20-22), §1.4.6 (pp. 23-25)"
tags: [argument, premise_indicator, conclusion_indicator, proposition]
triggers_es: ["por lo tanto", "por tanto", "en consecuencia", "luego", "por esto", "por lo anterior", "por esta razón", "por estas razones", "se sigue que", "así que", "podemos deducir que", "concluir que", "inferir que", "lo cual muestra que", "lo que indica que", "significa que", "como resultado", "de acuerdo con lo anterior", "dado que", "como", "porque", "la razón es que", "puede deducirse de", "en vista de", "puesto que", "ya que", "en efecto"]
triggers_en: ["therefore", "thus", "hence", "consequently", "so", "for this reason", "it follows that", "we can conclude that", "which shows that", "which means that", "as a result", "accordingly", "given that", "since", "because", "the reason is that", "can be inferred from", "in view of", "as", "for", "indeed"]
francisco_tools: []
priority: 1
---

## Propósito
Un argumento es un conjunto de proposiciones donde una (conclusión) se presenta como consecuencia de otras (premisas, Def. 1.6, p. 11). Visibilizar esa estructura es requisito para evaluar validez o fuerza y aclarar qué pide un prompt que "razona".

## Cuándo aplicar
- El input contiene indicadores de premisa o conclusión, justifica una petición con varias razones o encadena conclusiones intermedias.

## Procedimiento
1. Descarta lo no argumentativo: descripciones, narraciones, explicaciones o sentimientos sin tesis apoyada en razones (pp. 16, 19, 21).
2. Localiza indicadores: de conclusión ("por lo tanto", "en consecuencia", "luego", "así que", "se sigue que") y de premisa ("porque", "dado que", "puesto que", "ya que", "en vista de", pp. 20-21). Si faltan, pregunta qué tesis se defiende.
3. Delimita cada proposición con corchetes y numérala `{1}`, `{2}`… (p. 23).
4. Reescribe solo con números e indicadores: "`{1}` porque `{2}`; `{3}` porque `{4}`; en consecuencia `{5}`" (p. 24).
5. Traza el diagrama: flechas de cada premisa hacia lo que apoya; un nodo que recibe y emite flechas es conclusión intermedia; el que solo recibe es la conclusión global.
6. Anota premisas o conclusiones implícitas aparte (`premisas_implicitas_entimemas`) y excluye adornos sin función de apoyo (p. 21).

## Reglas
- La conclusión puede ir al inicio, en medio o al final (pp. 11-12).
- Validez califica la relación premisas→conclusión; "verdadero/falso" aplica a proposiciones, no al argumento (p. 13).
- El diagrama del libro no distingue apoyo conjunto vs. independiente (p. 23); si lo marcas, decláralo.

## Ejemplo
Entrada: "Migra todo a microservicios, porque el monolito no escala y el equipo desplegará por separado, ya que cada servicio tendrá su pipeline."
Diagnóstico: `{1}` migrar a microservicios (conclusión, va primero); `{2}` monolito no escala; `{3}` despliegues independientes; `{4}` pipeline por servicio. Diagrama: `{4}`→`{3}`, `{2}`→`{1}`, `{3}`→`{1}`. `{2}` carece de respaldo.
Corrección: "Evalúa migrar a microservicios. Razones: (a) el monolito no escala —aporta métricas—; (b) despliegues independientes por pipeline. Compara con alternativas antes de recomendar."

## Errores a evitar
- Asumir que la última frase es siempre la conclusión.
- Confundir "como" comparativo o "luego"/"since" temporales con indicadores.
- Omitir conclusiones intermedias conectando todo directo a la final.