---
name: falacias_formales_del_condicional
title_es: "Falacias del condicional: afirmación del consecuente y negación del antecedente"
title_en: "Conditional fallacies: affirming the consequent and denying the antecedent"
description: "Detecta inferencias con 'si… entonces' que concluyen el antecedente desde el consecuente o niegan el consecuente desde la negación del antecedente, y las verifica con validez_proposicional."
category: falacias_formales
source: "Bustamante, Lógica y argumentación, §2.5.4-2.5.5 (pp. 87-89) y §2.6 (pp. 92-95)"
tags: [conditional, deduction, argument, necessary_sufficient, negation]
triggers_es: ["si", "entonces", "cuando", "siempre que", "por lo tanto", "así que", "como no", "ya que", "porque", "debe ser que"]
triggers_en: ["if", "then", "whenever", "therefore", "so", "since", "because", "must be", "didn't", "unless"]
francisco_tools: [validez_proposicional]
priority: 1
---

## Propósito
Separar las dos formas válidas del condicional de sus dos imitaciones falaces. Ambas falacias nacen de tratar una condición suficiente como si fuera necesaria, o al revés (§2.6.1, p. 94).

## Cuándo aplicar
- El input tiene una regla «si A, B» (explícita o como «todo A es B», p. 89) y un hecho sobre A o B, y saca una conclusión o pide actuar según ella.
- Diagnósticos, atribuciones de causa, mensajes a clientes basados en reglas.

## Procedimiento
1. Aísla la regla y fórmala: `a -> b`. «Todo A es B» aplicado a un individuo también es `a -> b`.
2. Aísla el hecho (`a`, `b`, `~a`, `~b`) y la conclusión del usuario.
3. Llama `validez_proposicional(premisas=["a -> b", <hecho>], conclusion=<conclusión>)`.
4. Usa `nombre_forma`: `modus_ponens` y `modus_tollens` son válidos; `afirmacion_del_consecuente` y `negacion_del_antecedente` son el hallazgo.
5. Antes de reportar, pregunta si la regla era en realidad un «si y solo si» (ofertas, promesas y definiciones suelen entenderse así, p. 93). Si el usuario lo confirma, reformula con `<->` y vuelve a verificar.
6. Reescribe el prompt: la conclusión pasa a hipótesis («posible causa», «no se puede concluir») o se pide el dato que falta.

## Reglas
- Modus ponens: `a -> b`, `a` ⊢ `b` (p. 88). Modus tollens: `a -> b`, `~b` ⊢ `~a` (p. 89).
- Negación del antecedente: `a -> b`, `~a` ⊬ `~b` (p. 94).
- Afirmación del consecuente: `a -> b`, `b` ⊬ `a` (p. 95).
- Que la conclusión sea verdadera en el caso concreto no hace válida la forma.

## Ejemplo
Entrada: «Si el pedido supera 100 €, el envío es gratis. El pedido de Marta es de 80 €. Escríbele confirmando que tiene que pagar el envío.»
Diagnóstico: `validez_proposicional(premisas=["supera_100 -> envio_gratis", "~supera_100"], conclusion="~envio_gratis")` → `valido: false`, `nombre_forma: "negacion_del_antecedente"`, contraejemplo `{supera_100: false, envio_gratis: true}` (puede haber otras promociones).
Corrección: «Escribe a Marta explicando que su pedido (80 €) no alcanza el umbral de envío gratis por importe; antes de confirmar el cobro, comprueba si aplica otra promoción.» Si la política es «envío gratis solo si supera 100 €», usa `envio_gratis -> supera_100` y la conclusión pasa a ser modus tollens válido.

## Errores a evitar
- Reportar falacia cuando el contexto fija un bicondicional.
- Confundir modus tollens (niega el consecuente, válido) con negación del antecedente.
- Dar el veredicto sin llamar a Francisco.
- Acusar al usuario: describe la forma, no la persona.