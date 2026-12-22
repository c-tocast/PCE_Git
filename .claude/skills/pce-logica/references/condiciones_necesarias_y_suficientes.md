---
name: condiciones_necesarias_y_suficientes
title_es: "Condiciones necesarias, suficientes y bicondicional"
title_en: "Necessary and sufficient conditions and the biconditional"
description: "Traduce 'basta con', 'se requiere', 'solo si', 'si y solo si' a condicionales en sintaxis ASCII y verifica con Francisco si el usuario confundió necesaria con suficiente."
category: logica_proposicional
source: "Bustamante, Lógica y argumentación, §2.5.1-2.5.7 (pp. 86-92)"
tags: [necessary_sufficient, conditional, biconditional, definition]
triggers_es: ["es necesario", "es suficiente", "basta con", "se requiere", "requisito", "solo si", "sólo si", "si y solo si", "siempre que", "condición", "imprescindible"]
triggers_en: ["is required", "is necessary", "is enough", "sufficient", "only if", "if and only if", "iff", "requirement", "as long as", "prerequisite"]
francisco_tools: [validez_proposicional, equivalencia]
priority: 1
---

## Propósito
Evitar confundir requisito con garantía. A es suficiente para B si basta A para que ocurra B; A es necesaria si sin A no ocurre B (§2.5.1-2.5.2, p. 86). «Si A entonces B» expresa a la vez que A es suficiente para B y B necesaria para A (§2.5.6, p. 89).

## Cuándo aplicar
- Requisitos, políticas, criterios de acceso, reglas de negocio, definiciones.
- El usuario infiere el cumplimiento de B a partir de un requisito de B, o al revés.

## Procedimiento
1. Nombra cada condición con un átomo ASCII (`email_verificado`, `acceso_api`).
2. Traduce: «A basta para B» / «si A, B» → `a->b`; «A necesaria para B» / «B solo si A» / «sin A no hay B» → `b->a`; «A si y solo si B» → `a<->b`.
3. Contrapositiva válida: `a->b` ≡ `~b->~a` (verifica con `equivalencia` si dudas).
4. Formaliza la inferencia del usuario y llama `validez_proposicional(premisas=[...], conclusion="...")`.
5. Si es inválida, decide con el usuario si quiso un bicondicional (definiciones, ofertas, «solo si»); si no, reescribe la conclusión.

## Reglas
- Que A sea necesaria para B no dice nada de si B es necesaria para A (p. 86).
- «Solo si» introduce la condición NECESARIA; «si» introduce la SUFICIENTE (p. 90).
- Una definición es un «si y solo si» aunque se enuncie con «si» (p. 92): no reportes falacia sin confirmarlo.
- `equivalencia(a="a -> b", b="b -> a")` da `equivalentes: false`: el recíproco no es la misma regla.

## Ejemplo
Entrada: «Para obtener acceso a la API es necesario verificar el email. Escribe el mensaje de bienvenida diciendo que, en cuanto verifiquen su email, tendrán acceso a la API.»
Diagnóstico: requisito = `acceso_api->email_verificado`; el mensaje promete `email_verificado->acceso_api`.
`validez_proposicional(premisas=["acceso_api->email_verificado","email_verificado"], conclusion="acceso_api")` → `valido: false`, `afirmacion_del_consecuente`, contraejemplo `{acceso_api:false, email_verificado:true}`; `equivalencia` → `false`.
Corrección: «Indica que verificar el email es requisito obligatorio para solicitar acceso a la API y enumera los demás requisitos sin prometer acceso inmediato.» (Si es el único requisito, pregunta y usa `acceso_api<->email_verificado`.)

## Errores a evitar
- Leer «solo si» como «si».
- Tratar todo «si» como bicondicional sin preguntar.
- Escribir operadores fuera de la sintaxis (`=>`, `and`, `¬`): usa `~ & | -> <->`.
- Superar 12 átomos en `validez_proposicional`/`equivalencia` (divide la regla); para prompts de sistema multirregla usa `verificar_reglas` (hasta 20 átomos).