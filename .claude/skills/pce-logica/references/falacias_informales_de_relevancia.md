---
name: falacias_informales_de_relevancia
title_es: "Falacias informales de relevancia"
title_en: "Informal fallacies of relevance"
description: "Detecta razones que no tienen relación con la verdad de la conclusión: ataques a la persona, autoridad indebida, popularidad, emoción y tradición."
category: falacias_informales
source: "fuente: fuera de Bustamante (catálogo clásico de lógica informal)"
tags: [personal_attack, tu_quoque, authority, popularity, emotional_appeal, tradition, red_herring]
triggers_es: ["lo dijo", "según el experto", "todo el mundo", "la mayoría", "siempre se ha hecho", "tú también", "no sabe nada", "es obvio que", "cualquiera sabe", "porque lo dice"]
triggers_en: ["everyone", "most people", "experts say", "always been done", "you too", "he doesn't know", "obviously", "because he said", "trust me"]
francisco_tools: []
priority: 2
---

## Propósito
Identificar premisas que se presentan como apoyo pero son **irrelevantes** para la conclusión. La conclusión puede ser verdadera o falsa: lo defectuoso es la razón ofrecida.

## Cuándo aplicar
Cuando el prompt justifica una decisión o una afirmación con quién lo dijo, cuántos lo creen, qué se siente o qué se acostumbra, en lugar de con evidencia sobre el asunto.

## Procedimiento
1. Aísla la conclusión (qué se pide o se afirma) y la razón dada.
2. Pregunta: si la razón fuera falsa, ¿cambiaría la verdad de la conclusión? Si no, la razón es irrelevante.
3. Clasifica:
   - `ad_hominem`: se descarta una idea atacando a quien la sostiene.
   - `tu_quoque`: se rechaza una crítica porque quien critica también incurre en ello.
   - `apelacion_autoridad_indebida`: la autoridad no es experta en ese tema, es anónima ("los expertos"), o su opinión sustituye la evidencia verificable.
   - `ad_populum`: algo es correcto porque muchos lo hacen o lo creen.
   - `apelacion_emocion`: miedo, lástima o entusiasmo reemplazan las razones.
   - `apelacion_tradicion`: es correcto porque "siempre se ha hecho así".
   - `pista_falsa`: se introduce un tema distinto que desvía la cuestión.
4. Conserva la intención legítima del usuario y reemplaza la razón irrelevante por el criterio verificable que sí importa (requisitos, datos, pruebas, documentación).

## Reglas
- Citar a un experto **en su campo** y con la fuente verificable no es falacia: es una premisa débil o fuerte según su respaldo.
- La popularidad es relevante solo cuando la pregunta trata de popularidad (p. ej., "¿qué librería tiene más usuarios?").
- No acuses de falacia por el tono: busca la razón irrelevante.

## Ejemplo
**Entrada:** "Usa `eval()` en el parser; el líder técnico dice que es seguro y todo el equipo lo hace así."
**Diagnóstico:** `apelacion_autoridad_indebida` + `ad_populum`. La seguridad de `eval()` depende de si el input es confiable, no de quién lo aprueba.
**Corrección:** "Implementa el parser sin `eval()`. Si consideras que `eval()` es necesario, justifícalo indicando de dónde viene el input y cómo se valida."

## Errores a evitar
- Eliminar la petición del usuario junto con la razón falaz.
- Confundir una analogía débil o una generalización con una falacia de relevancia (usa sus skills).