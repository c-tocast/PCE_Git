---
name: pce-logica
description: Índice de las 25 skills de lógica y prompting del agente PCE (falacias, silogismos, formalización proposicional, inconsistencia de restricciones, compilador de prompts). Úsala para elegir qué archivo de references/ leer según las señales del input.
---

# pce-logica

Las skills están en `.claude/skills/pce-logica/references/<archivo>`; léelas con `Read`. Cada archivo trae en su frontmatter `description`, `category`, `tags`, `triggers_es`, `triggers_en` y `francisco_tools`.

## Reglas de selección (paso 2 del flujo de PCE)

- Lee siempre `responsabilidades_autor_lector.md` y `formalizacion_proposicional.md`.
- Añade, según las señales del input (compara con `triggers_es`/`triggers_en` y `tags` de cada archivo):
  - falacias formales o informales (`category: falacias_formales` / `falacias_informales`);
  - silogismos y cuantificadores (`category: silogistica`, `logica_predicados`);
  - restricciones o reglas que pueden chocar (`inconsistencia_de_restricciones.md`, `problemas_de_razonamiento_logico.md`).
- `compilador_de_prompts.md` es obligatorio en el paso 5 (compilación y entrega).
- `formatos_de_prompt.md` es obligatorio en los pasos 1 y 5 cuando el formato de entrada o de salida no es XML. Nota: `compilador_de_prompts.md` habla de XML; el mapeo canónico de `formatos_de_prompt.md` extiende su semántica a YAML, JSON, Markdown con frontmatter y Markdown.

## Índice (archivo: propósito; `francisco_tools`)

| Archivo | Propósito | francisco_tools |
|---|---|---|
| argumento_por_analogia.md | Evalúa razonamientos que trasladan una propiedad de una situación a otra por su parecido | - |
| compilador_de_prompts.md | Ensambla el prompt final: XML constraint-first (persistente) o mensaje breve (transitorio) | consistencia, verificar_reglas |
| condicional_no_es_argumento.md | Evita leer un "si… entonces" como si afirmara su antecedente o consecuente | validez_proposicional |
| condiciones_necesarias_y_suficientes.md | Traduce "basta con", "se requiere", "solo si", "si y solo si" y detecta necesaria vs. suficiente | validez_proposicional, equivalencia |
| cuantificadores_en_lenguaje_natural.md | Desambigua cuantificadores implícitos o vagos (plurales sin cuantificador, "algunos") | - |
| cuantificadores_y_negacion.md | Corrige lecturas erróneas de "todos/algunos/ninguno" y las reduce a forma proposicional o silogística | equivalencia, silogismo, validez_proposicional |
| deductivo_vs_inductivo.md | Clasifica la pretensión del argumento (certeza vs. probabilidad) y el criterio (validez vs. fuerza) | validez_proposicional |
| estructura_argumento_e_indicadores.md | Identifica premisas y conclusión(es) con indicadores léxicos, numera y diagrama dependencias | - |
| falacias_formales_del_condicional.md | Detecta afirmación del consecuente y negación del antecedente | validez_proposicional |
| falacias_informales_de_ambiguedad.md | Equívoco, anfibología, composición/división, hombre de paja, vaguedad | - |
| falacias_informales_de_presuncion.md | Falso dilema, pregunta compleja, petición de principio, pendiente resbaladiza, ignorancia, causa falsa | consistencia |
| falacias_informales_de_relevancia.md | Razones irrelevantes: ataque a la persona, autoridad indebida, popularidad, emoción, tradición | - |
| formalizacion_proposicional.md | Traduce frases a átomos con glosario y fórmulas ASCII (~ & \| -> <->) para Francisco | equivalencia, verificar_reglas |
| formatos_de_prompt.md | Mapeo canónico del prompt persistente a YAML, JSON, Markdown+frontmatter y Markdown (ejemplos válidos) | - |
| frases_y_proposiciones.md | Clasifica frases (declarativa, interrogativa, imperativa) y descompone proposiciones compuestas | - |
| generalizacion_inductiva.md | Evalúa generalizaciones desde muestras: tamaño, representatividad, estadísticas | dividir, multiplicar, evaluar_expresion |
| inconsistencia_de_restricciones.md | Detecta instrucciones que no pueden cumplirse a la vez o se solapan y propone resolución re-verificada | consistencia, verificar_reglas |
| premisas_implicitas_entimemas.md | Hace explícito el supuesto no dicho que conecta razones y conclusión | validez_proposicional |
| problemas_de_razonamiento_logico.md | Numera y formaliza restricciones de asignación/orden y verifica que tengan solución | consistencia |
| proposiciones_categoricas_y_venn.md | Clasifica A/E/I/O, distribución y diagramas de Venn; detecta inversiones ilegítimas | validez_proposicional |
| razonamiento_abductivo.md | Trata como hipótesis la causa inferida de una regla y un efecto; exige alternativas | validez_proposicional |
| refutacion_por_analogia_logica.md | Muestra la invalidez de un argumento con otro de la misma forma y conclusión falsa | validez_proposicional, silogismo |
| responsabilidades_autor_lector.md | Base para parafrasear la intención del usuario; separa datos con y sin respaldo | - |
| silogismo_categorico.md | Formaliza silogismos de dos premisas y obtiene su validez con `silogismo` | silogismo |
| tecnicas_de_demostracion_y_contraejemplo.md | Separa hipótesis y tesis, detecta pruebas del recíproco, refuta universales con contraejemplo | validez_proposicional, equivalencia, evaluar_expresion |
| validez_y_consecuencia_logica.md | Verifica si la conclusión se sigue de las premisas y si dos formulaciones equivalen | validez_proposicional, consistencia, tabla_verdad, equivalencia |
