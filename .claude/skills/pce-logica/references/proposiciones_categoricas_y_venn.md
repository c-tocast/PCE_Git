---
name: proposiciones_categoricas_y_venn
title_es: "Proposiciones categóricas A/E/I/O, distribución y diagramas de Venn"
title_en: "Categorical propositions A/E/I/O, distribution and Venn diagrams"
description: "Clasifica enunciados de clases en A/E/I/O, marca qué términos están distribuidos y detecta inversiones ilegítimas (p. ej. de 'todo S es P' a 'todo P es S')."
category: silogistica
source: "Bustamante, Lógica y argumentación, §2.2 (pp. 66-67) y §2.4.1-2.4.4 (pp. 78-80); traducción a condicional §2.5.5 (p. 89)"
tags: [quantifier_universal, quantifier_existential, proposition, categorical_syllogism, negation]
triggers_es: ["todo", "todos los", "ningún", "ninguna", "algún", "algunos", "no son", "son todos", "solo los", "cualquier"]
triggers_en: ["all", "every", "no", "none of", "some", "are not", "any", "only"]
francisco_tools: [validez_proposicional]
priority: 2
---

## Propósito
Dar forma precisa a afirmaciones sobre clases para distinguir qué dicen y qué no. Una proposición categórica afirma o niega que la clase sujeto (S) esté contenida, total o parcialmente, en la clase predicado (P, §2.2, p. 66).

## Cuándo aplicar
- El input relaciona dos clases («todos los clientes X usan Y», «ningún módulo Z…»), invierte una regla de clases o precede a `silogismo_categorico`.

## Procedimiento
1. Identifica S y P; lleva a forma estándar: A «Todo S es P», E «Ningún S es P», I «Algún S es P», O «Algún S no es P» (convierte verbos: «usan X» → «son usuarios de X»).
2. Marca distribución (+ = todos los miembros): A: S+ P−; E: S+ P+; I: S− P−; O: S− P+ (p. 67).
3. Diagrama de Venn (pp. 79-80): A vacía S fuera de P; E vacía S∩P; I marca un elemento en S∩P; O marca uno en S fuera de P.
4. Compara la inferencia con el diagrama: si exige una región no vaciada ni marcada, no se sigue.
5. Para un caso individual, traduce A a condicional (p. 89): «Todo S es P» → `s->p` y verifica con `validez_proposicional`.

## Reglas
- «Ningún S es P» equivale a «Ningún P es S»; «Todo S es P» NO equivale a «Todo P es S».
- Un término no distribuido no autoriza conclusiones sobre todos sus miembros.
- Vaciar una región (A/E) no implica existencia; solo I y O afirman existencia (lectura moderna).
- La negación va en la cópula («no es», forma O), no dentro del predicado.

## Ejemplo
Entrada: «Todos nuestros clientes enterprise usan SSO. Escribe la consulta SQL que marque como enterprise toda cuenta con SSO.»
Diagnóstico: premisa A (S = enterprise +, P = SSO −). La consulta invierte A ilegítimamente («todo SSO es enterprise»). En Venn solo está vacía «enterprise sin SSO». Por cuenta: `validez_proposicional(premisas=["enterprise->sso","sso"], conclusion="enterprise")` → `valido: false`, `afirmacion_del_consecuente`.
Corrección: «Escribe el SQL para listar cuentas con SSO; para marcar enterprise usa el campo de plan, pues usar SSO no implica ser enterprise.»

## Errores a evitar
- Confundir «Ningún S es P» (E) con «No todo S es P» (O).
- Leer «algunos» como «no todos» (`cuantificadores_en_lenguaje_natural`).
- Meter negaciones en términos creando un cuarto término; el veredicto lo da Francisco.