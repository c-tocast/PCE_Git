---
name: inconsistencia_de_restricciones
title_es: "Inconsistencia de restricciones en un prompt"
title_en: "Inconsistent constraints in a prompt"
description: "Detecta con consistencia o verificar_reglas qué instrucciones no pueden cumplirse a la vez o se solapan y propone una resolución re-verificada"
category: prompting
source: "Bustamante, Lógica y argumentación, §3.13 (pp. 152-154) y §3.14.2 (pp. 156-157)"
tags: [contradiction, constraints, question_or_command, persistent_prompt, transient_prompt]
triggers_es: ["siempre", "nunca", "máximo", "mínimo", "como máximo", "exhaustivo", "todos los detalles", "solo", "únicamente", "sin excepción", "obligatoriamente", "no uses", "debe"]
triggers_en: ["always", "never", "at most", "at least", "maximum", "exhaustive", "every detail", "only", "without exception", "must", "do not use", "strictly"]
francisco_tools: [consistencia, verificar_reglas]
priority: 1
---

## Propósito
Un conjunto de instrucciones es inconsistente si no existe forma de cumplirlas todas a la vez (Def. 3.40, p. 153); además, reglas condicionales pueden parecer consistentes por vacuidad (`condicion` falsa) y aun así chocar cuando coinciden sus disparadores. Esta skill localiza el choque mínimo o solapamiento y lo repara.

## Cuándo aplicar
- Prompts (especialmente persistentes) con múltiples restricciones de formato, extensión, tono, destinatario o alcance.
- Reglas condicionales ("si C, entonces E") o más de 12 átomos / 500 caracteres (hasta 20 reglas y 20 átomos).
- Verificación final de todo prompt reconstruido.

## Procedimiento
1. Enumera cada instrucción con mapa índice→texto (base 0). Si es condicional, sepárala como `{condicion, efecto, texto}`; si es incondicional, deja `condicion: ""`.
2. Agrega como `supuestos` (máx. 12) las incompatibilidades de dominio evidentes (p. ej. `exhaustivo->~max50`, `saludo_a->~saludo_b`, `tono_firme->~tono_amigable`).
3. Para ≤12 átomos y ≤500 caracteres sin condicionales, usa `consistencia(formulas)`; si hay reglas `{condicion, efecto}` o >12 átomos / >500 caracteres, usa `verificar_reglas(reglas, supuestos)` (máx. 20 reglas, 12 supuestos, 20 átomos, 2000 caracteres totales y 500 por fórmula).
4. Revisa `consistente`, `nucleo_inconsistente`, `conflictos_solapamiento` (reglas activables juntas con efectos incompatibles) y `reglas_inactivables` (condición imposible bajo las reglas base).
5. Si faltan prioridades o supuestos clave, agrupa hasta 3–4 subpreguntas concretas numeradas en un único mensaje (máximo 2 rondas).
6. Resuelve modificando solo las reglas en conflicto: define **jerarquía explícita** (`Prioridad 1 > Prioridad 2 > Regla base`), **excepciones** (`~excepcion->a`), **debilitamiento** o **separación de alcance**.
7. Vuelve a verificar el conjunto reparado con la misma herramienta; entrega solo cuando devuelva `consistente: true`, `conflictos_solapamiento: []` y `reglas_inactivables: []`.

## Reglas
- No confundas premisas inconsistentes con premisas + `~C` inconsistentes (eso indica argumento válido, p. 157).
- Tensiones vagas ("breve" vs. "detallado") sin cuantificar son `vagueness`, no contradicción.
- No borres restricciones fuera del núcleo ni inventes supuestos para forzar un choque.

## Ejemplo
Entrada (sistema): "Sé amigable siempre. Si el caso es AMBER, usa tono firme. Si falta el nombre, saluda 'Dear Partner'; si es formal, usa 'Dear [Nombre]'."
Diagnóstico (`verificar_reglas`): `conflictos_solapamiento` detecta choque entre tono firme AMBER y amigable, y entre saludos al faltar nombre.
Corrección: "Prioridad 1: si AMBER, tono firme. Prioridad 2: si falta nombre, 'Dear Partner'. Regla base: tono amigable y 'Dear [Nombre]'." Re-verificación → `consistente: true`, sin solapamientos.

## Errores a evitar
- Usar solo `consistencia` en reglas condicionales (da `true` por vacuidad aunque se solapen).
- Agrupar varias reglas en una fórmula o eliminar restricciones valiosas sin preguntar.
- Entregar el prompt sin re-verificar tras resolver los conflictos.