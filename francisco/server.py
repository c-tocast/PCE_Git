"""Francisco: servidor MCP (stdio) determinista. Sin LLM, sin red (salvo embeddings locales de Ollama), sin eval/exec.

Herramientas: calculadora (calc_core), logica proposicional, silogismos y skills dinamicas.
"""
from __future__ import annotations

import functools
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from mcp.server.mcpserver import MCPServer  # noqa: E402  (mcp 2.x)
from mcp.server.mcpserver.exceptions import ToolError  # noqa: E402

from francisco import calc_core, logic_core, skills_index, syllogism_core  # noqa: E402
from francisco.logic_core import verificar_reglas  # noqa: E402

CALC_DESCRIPCIONES = {
    "sumar": "Suma una lista de numeros.",
    "restar": "a - b.",
    "multiplicar": "a x b.",
    "dividir": "a / b (error si b = 0).",
    "potencia": "base ^ exponente (|exponente| <= 100).",
    "raiz_cuadrada": "Raiz cuadrada (valor >= 0).",
    "log10": "Logaritmo base 10 (valor > 0).",
    "evaluar_expresion": "Evalua una expresion aritmetica segura (+ - * / ** % y parentesis; max 200 caracteres).",
    "roi": "ROI % = ganancia / inversion x 100.",
    "margen": "Margen % = (precio - costo) / precio x 100.",
    "markup": "Markup % = (precio - costo) / costo x 100.",
    "punto_equilibrio_unidades": "Unidades para cubrir costos fijos: fijos / (precio - costo_variable).",
    "cambio_porcentual": "Cambio % entre valor anterior y nuevo.",
    "interes_compuesto": "Monto final con interes compuesto; tasa en % por periodo (5 = 5%).",
    "cagr": "Tasa de crecimiento anual compuesta en %.",
    "valor_presente": "Valor presente; tasa en % por periodo.",
    "valor_futuro": "Valor futuro; tasa en % por periodo.",
    "van": "Valor actual neto; tasa en %; flujos[0] ocurre en t=0.",
    "tir": "Tasa interna de retorno en % (biseccion); requiere flujos con signos mixtos.",
    "cac": "Costo de adquisicion de cliente = gasto / clientes.",
    "ltv": "LTV = ingreso_promedio x margen_bruto% / churn% (porcentajes como 80 = 80%).",
    "cpm": "Costo por mil impresiones.",
    "rpm": "Ingreso por mil vistas.",
    "tasa_engagement": "Engagement % = interacciones / base x 100.",
    "tasa_conversion": "Conversion % = conversiones / visitas x 100.",
    "regalias_ebook_kdp": "Regalias de ebook KDP (plan '70' o '35'). Parametros editables: verificar en KDP.",
    "regalias_tapa_blanda_kdp": "Regalias de tapa blanda KDP = precio x tasa - costo_impresion. Verificar en KDP.",
    "convertir_moneda": "monto x tasa; la tasa la aporta siempre el usuario (no se consulta en linea).",
    "regla_reinversion": "Neto semanal -> base = min(max(neto,0), umbral) y reinversion = max(neto-umbral, 0).",
}

mcp = MCPServer("Francisco-el-matematico", instructions=(
    "Francisco-el-matematico: herramientas deterministas (sin LLM) para calculo, logica proposicional "
    "(validez, consistencia, verificacion de reglas, tablas de verdad, equivalencia), silogismos categoricos y busqueda "
    "de skills dinamicas. Formulas: atomos [a-z][a-z0-9_]*, ~ & | -> <-> y parentesis."
))


def _expose_errors(fn):
    """Errores de validacion/calculo -> ToolError para que el mensaje llegue al cliente."""

    @functools.wraps(fn)
    def wrapper(*args: Any, **kwargs: Any):
        try:
            return fn(*args, **kwargs)
        except (ValueError, ZeroDivisionError, OverflowError, RecursionError) as exc:
            msg = str(exc) or exc.__class__.__name__
            raise ToolError(msg) from None

    return wrapper


for _fn in calc_core.TOOLS:
    mcp.add_tool(_expose_errors(_fn), name=_fn.__name__, description=CALC_DESCRIPCIONES[_fn.__name__])

LOGIC_TOOLS = [
    (logic_core.validez_proposicional,
     "Valida un argumento proposicional: premisas (lista de formulas ASCII) y conclusion. "
     "Devuelve valido, contraejemplo, forma y nombre_forma (modus_ponens, modus_tollens, ...)."),
    (logic_core.consistencia,
     "Consistencia logica proposicional (consistency / contradiction / constraints / SAT check): comprueba si un conjunto de formulas o restricciones "
     "es consistente y satisfacible sin contradiccion; si es inconsistente, devuelve el nucleo minimo inconsistente como indices BASE 0 (nucleo_inconsistente)."),
    (verificar_reglas,
     "Verifica consistencia base, reglas inactivables y conflictos por solapamiento de condiciones entre reglas "
     "(max 20 reglas, 12 supuestos, 20 atomos, 2000 chars totales, 500 por formula; indices base 0)."),
    (logic_core.tabla_verdad, "Tabla de verdad (max 6 atomos) y clasificacion: tautologia, contradiccion o contingencia."),
    (logic_core.equivalencia, "Decide si dos formulas son logicamente equivalentes (con contraejemplo si no)."),
    (syllogism_core.silogismo,
     "Evalua un silogismo categorico A/E/I/O (mayor, menor, conclusion con tipo, sujeto, predicado): "
     "valido, modo, figura y reglas violadas."),
    (skills_index.buscar_skills_dinamicas,
     "Busca fragmentos de skills dinamicas por similitud semantica con la consulta (usar la PARAFRASIS, no el input crudo); "
     "devuelve hasta 5 chunks (k <= 5, default 5) de skills planas (<tema>/*.md) o anidadas (<tema>/<skill>/SKILL.md, p. ej. tema='Gus')."),
    (skills_index.indexar_skills_dinamicas, "(Re)indexa las skills dinamicas (todas o un tema)."),
]
for _fn, _desc in LOGIC_TOOLS:
    mcp.add_tool(_expose_errors(_fn), name=_fn.__name__, description=_desc)


def main() -> None:
    try:
        from dotenv import load_dotenv

        load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    except ImportError:  # pragma: no cover
        pass
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
