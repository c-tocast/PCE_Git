---
name: argumento_por_analogia
title_es: "Argumento por analogía"
title_en: "Argument by analogy"
description: "Evalúa razonamientos que trasladan una propiedad de una situación a otra por su parecido; verifica premisas, relevancia y número de semejanzas, diferencias decisivas y modulación de la conclusión."
category: induccion
source: "Bustamante, Lógica y argumentación, §1.6.7 (pp. 48-50)"
tags: [analogy, induction, argument]
triggers_es: ["como", "igual que", "al igual que", "lo mismo que", "es como", "parecido a", "similar a", "a mí me funcionó", "si a él le funcionó", "si a ellos", "del mismo modo", "por analogía"]
triggers_en: ["like", "just like", "the same as", "it's like", "similar to", "it worked for me", "if it worked for", "in the same way", "by analogy", "as with"]
francisco_tools: []
priority: 2
---

## Propósito
La analogía infiere que una situación R tiene una característica D porque comparte con otra situación S las características A, B, C, y S tiene D (p. 49). Forma típica: "X es B porque X es como los A, y los A son B" (p. 48). Es inductiva: solo hace razonable la conclusión, nunca la garantiza.

## Cuándo aplicar
- El usuario pide aplicar a su caso lo que funcionó en otro ("hazlo como Netflix").
- Se trasladan diagnósticos, tratamientos o soluciones entre casos parecidos.
- Se compara un sistema, persona o producto con otro para concluir algo nuevo.

## Procedimiento
1. Escribe el esquema: S (caso fuente), R (caso destino), semejanzas A, B, C…, propiedad trasladada D.
2. Condición 1 — premisas verdaderas: ¿S tiene realmente D y R realmente comparte A, B, C?
3. Condición 2 — relevancia: ¿las semejanzas tienen relación con D? Semejanzas relevantes para una conclusión pueden no serlo para otra (Ej. 1.38, p. 50).
4. Condición 3 — número: ¿hay suficientes semejanzas significativas?
5. Busca diferencias: una sola diferencia relevante puede anular la analogía entera (p. 50). Pregunta por ella si falta información.
6. Condición 4 — modulación: la conclusión debe decir "es posible/razonable que", no "seguro que".
7. Reescribe el prompt explicitando la comparación y pidiendo verificar la diferencia crítica.

## Reglas
- Una semejanza aislada no basta para una buena analogía.
- La fuerza se califica (fuerte/débil); no la llames válida o inválida.
- En salud, seguridad o dinero, una diferencia relevante no verificada obliga a no recomendar por analogía (p. 49).

## Ejemplo
Entrada: "Mi compañero tenía el mismo error 500 en su servidor y lo arregló subiendo la RAM. Dame el comando para subir la RAM de mi VM, que seguro es lo mismo."
Diagnóstico: S = servidor del compañero, R = VM del usuario; semejanza única: error 500. El síntoma es poco específico (muchas causas), no se verificó ninguna otra semejanza relevante (logs, carga, stack) y la conclusión se da como certeza ("seguro"). Analogía débil.
Corrección: "Tengo un error 500 en mi VM. A un compañero con el mismo síntoma se le resolvió aumentando RAM. Indícame cómo revisar logs y uso de memoria para confirmar si la causa es la misma, y solo si lo es, cómo aumentar la RAM."

## Errores a evitar
- Contar semejanzas irrelevantes para la propiedad trasladada.
- Ignorar una diferencia decisiva porque hay muchas semejanzas.
- Confundir con la refutación por analogía lógica (deductiva), que compara formas, no casos.