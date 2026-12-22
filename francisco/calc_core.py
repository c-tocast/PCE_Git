"""Deterministic calculator core (no LLM, no network).

All arithmetic uses ``decimal.Decimal`` with a fixed context (precision 28,
ROUND_HALF_UP). Every public function returns a dict of strings such as
``{"resultado": "12.34", "formula": "..."}`` so callers (MCP server, ledger
scripts) never depend on binary floating point.

Importable by other scripts: ``sys.path.insert(0, "tools/calc-mcp")``.
"""
from __future__ import annotations

import ast
import functools
from decimal import (
    ROUND_CEILING,
    ROUND_HALF_UP,
    Context,
    Decimal,
    DivisionByZero,
    InvalidOperation,
    Overflow,
    localcontext,
)
from typing import Any, Callable, Sequence

PRECISION = 28
MAX_EXPONENTE = 100          # |exponent| cap for potencia / evaluar_expresion
MAX_EXPR_LEN = 200
MAX_FLUJOS = 600
MAX_DECIMALES = 20
_MAX_ADJUSTED = 1000         # reject absurd magnitudes such as 1e999999
_CTX = Context(prec=PRECISION, rounding=ROUND_HALF_UP)

NOTA_KDP = "Valores de KDP cambian con el tiempo: verificar en KDP."


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def to_decimal(valor: Any, nombre: str = "valor") -> Decimal:
    """Convert a number or numeric string to Decimal via ``Decimal(str(x))``.

    Rejects booleans, NaN, Infinity, empty strings and absurd magnitudes.
    """
    if isinstance(valor, bool):
        raise ValueError(f"'{nombre}' no puede ser booleano.")
    if isinstance(valor, str):
        valor = valor.strip()
        if not valor:
            raise ValueError(f"'{nombre}' esta vacio.")
    elif not isinstance(valor, (int, float, Decimal)):
        raise ValueError(f"'{nombre}' debe ser un numero o texto numerico.")
    try:
        d = Decimal(str(valor))
    except InvalidOperation:
        raise ValueError(f"'{nombre}' no es un numero valido: {str(valor)[:40]!r}") from None
    if not d.is_finite():
        raise ValueError(f"'{nombre}' no puede ser NaN ni infinito.")
    if abs(d.adjusted()) > _MAX_ADJUSTED:
        raise ValueError(f"'{nombre}' es demasiado grande o pequeno.")
    return d


def _dec(decimales: Any) -> int:
    if isinstance(decimales, bool) or not isinstance(decimales, int):
        raise ValueError("'decimales' debe ser un entero.")
    if not 0 <= decimales <= MAX_DECIMALES:
        raise ValueError(f"'decimales' debe estar entre 0 y {MAX_DECIMALES}.")
    return decimales


def _fmt(valor: Decimal, decimales: int) -> str:
    if not valor.is_finite():
        raise ValueError("Operacion matematica invalida o fuera de rango.")
    if valor != 0 and valor.adjusted() > _MAX_ADJUSTED:
        raise ValueError("Resultado matematico fuera de rango.")
    needed_prec = max(PRECISION, (max(valor.adjusted(), 0) + 1) + decimales + 2)
    with localcontext(Context(prec=needed_prec, rounding=ROUND_HALF_UP)):
        q = valor.quantize(Decimal(1).scaleb(-decimales), rounding=ROUND_HALF_UP)
    if q == 0:
        q = abs(q)  # avoid "-0.00"
    return format(q, "f")


def _out(valor: Decimal, decimales: int, formula: str, **extra: Any) -> dict:
    res: dict = {"resultado": _fmt(valor, decimales), "formula": formula}
    res.update(extra)
    return res


def _calc(fn: Callable) -> Callable:
    """Run ``fn`` inside the fixed Decimal context and normalise errors."""

    @functools.wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> dict:
        with localcontext(_CTX):
            try:
                return fn(*args, **kwargs)
            except DivisionByZero:
                raise ValueError("Division por cero.") from None
            except (InvalidOperation, Overflow):
                raise ValueError("Operacion matematica invalida o fuera de rango.") from None

    return wrapper


def _div(a: Decimal, b: Decimal, nombre: str = "divisor") -> Decimal:
    if b == 0:
        raise ValueError(f"Division por cero: '{nombre}' no puede ser 0.")
    return a / b


def _lista(valores: Any, nombre: str) -> list[Decimal]:
    if isinstance(valores, (str, bytes)) or not isinstance(valores, Sequence):
        raise ValueError(f"'{nombre}' debe ser una lista de numeros.")
    if not 1 <= len(valores) <= MAX_FLUJOS:
        raise ValueError(f"'{nombre}' debe tener entre 1 y {MAX_FLUJOS} elementos.")
    return [to_decimal(f, f"{nombre}[{i}]") for i, f in enumerate(valores)]


def _npv(tasa: Decimal, flujos: list[Decimal]) -> Decimal:
    if tasa <= -1:
        raise ValueError("La tasa debe ser mayor que -100%.")
    base = 1 + tasa
    total = Decimal(0)
    for t, f in enumerate(flujos):
        total += f / (base ** t)
    return total


def _factor(tasa_pct: Decimal) -> Decimal:
    f = 1 + tasa_pct / 100
    if f <= 0:
        raise ValueError("La tasa debe ser mayor que -100%.")
    return f


# --------------------------------------------------------------------------
# Basic
# --------------------------------------------------------------------------
@_calc
def sumar(valores: Sequence[Any], decimales: int = 2) -> dict:
    """Sum a list of numbers."""
    dec = _dec(decimales)
    ds = _lista(valores, "valores")
    total = sum(ds, Decimal(0))
    return _out(total, dec, "suma de " + str(len(ds)) + " valores")


@_calc
def restar(a: Any, b: Any, decimales: int = 2) -> dict:
    dec = _dec(decimales)
    x, y = to_decimal(a, "a"), to_decimal(b, "b")
    return _out(x - y, dec, f"{x} - {y}")


@_calc
def multiplicar(a: Any, b: Any, decimales: int = 2) -> dict:
    dec = _dec(decimales)
    x, y = to_decimal(a, "a"), to_decimal(b, "b")
    return _out(x * y, dec, f"{x} x {y}")


@_calc
def dividir(a: Any, b: Any, decimales: int = 2) -> dict:
    dec = _dec(decimales)
    x, y = to_decimal(a, "a"), to_decimal(b, "b")
    return _out(_div(x, y, "b"), dec, f"{x} / {y}")


def _check_exp(e: Decimal) -> None:
    if abs(e) > MAX_EXPONENTE:
        raise ValueError(f"Exponente fuera de rango: |exponente| debe ser <= {MAX_EXPONENTE}.")


def _check_periodos(n: Decimal) -> None:
    if abs(n) > MAX_EXPONENTE:
        raise ValueError(f"'periodos' fuera de rango: |periodos| debe ser <= {MAX_EXPONENTE}.")


@_calc
def potencia(base: Any, exponente: Any, decimales: int = 2) -> dict:
    dec = _dec(decimales)
    b, e = to_decimal(base, "base"), to_decimal(exponente, "exponente")
    _check_exp(e)
    if b == 0 and e < 0:
        raise ValueError("Division por cero: 0 elevado a exponente negativo.")
    return _out(b ** e, dec, f"{b} ^ {e}")


@_calc
def raiz_cuadrada(valor: Any, decimales: int = 2) -> dict:
    dec = _dec(decimales)
    x = to_decimal(valor, "valor")
    if x < 0:
        raise ValueError("No existe raiz cuadrada real de un numero negativo.")
    return _out(x.sqrt(), dec, f"raiz({x})")


@_calc
def log10(valor: Any, decimales: int = 2) -> dict:
    dec = _dec(decimales)
    x = to_decimal(valor, "valor")
    if x <= 0:
        raise ValueError("log10 requiere un valor mayor que 0.")
    return _out(x.log10(), dec, f"log10({x})")


# --- safe expression evaluator ---------------------------------------------
def _eval_node(node: ast.AST) -> Decimal:
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant):
        v = node.value
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise ValueError("Solo se permiten numeros en la expresion.")
        return to_decimal(v, "numero")
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        v = _eval_node(node.operand)
        return -v if isinstance(node.op, ast.USub) else v
    if isinstance(node, ast.BinOp):
        left, right = _eval_node(node.left), _eval_node(node.right)
        op = node.op
        if isinstance(op, ast.Add):
            return left + right
        if isinstance(op, ast.Sub):
            return left - right
        if isinstance(op, ast.Mult):
            return left * right
        if isinstance(op, ast.Div):
            return _div(left, right)
        if isinstance(op, ast.Mod):
            if right == 0:
                raise ValueError("Division por cero en modulo.")
            return left % right
        if isinstance(op, ast.Pow):
            _check_exp(right)
            if left == 0 and right < 0:
                raise ValueError("Division por cero: 0 elevado a exponente negativo.")
            return left ** right
        raise ValueError("Operador no permitido.")
    raise ValueError("Expresion no permitida: solo numeros, + - * / ** % y parentesis.")


@_calc
def evaluar_expresion(expr: str, decimales: int = 2) -> dict:
    """Safely evaluate an arithmetic expression (no eval/exec, no names/calls)."""
    dec = _dec(decimales)
    if not isinstance(expr, str):
        raise ValueError("'expr' debe ser texto.")
    if len(expr) > MAX_EXPR_LEN:
        raise ValueError(f"Expresion demasiado larga (max {MAX_EXPR_LEN} caracteres).")
    if not expr.strip():
        raise ValueError("Expresion vacia.")
    try:
        tree = ast.parse(expr.strip(), mode="eval")
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        raise ValueError("Expresion con sintaxis invalida.") from None
    try:
        valor = _eval_node(tree)
    except RecursionError:
        raise ValueError("Expresion demasiado anidada.") from None
    return _out(valor, dec, f"evaluar({expr.strip()})")


# --------------------------------------------------------------------------
# Finance / marketing  (percentages are expressed as 5 = 5 %)
# --------------------------------------------------------------------------
@_calc
def roi(ganancia: Any, inversion: Any, decimales: int = 2) -> dict:
    dec = _dec(decimales)
    g, i = to_decimal(ganancia, "ganancia"), to_decimal(inversion, "inversion")
    return _out(_div(g, i, "inversion") * 100, dec, "ROI % = ganancia / inversion x 100")


@_calc
def margen(precio: Any, costo: Any, decimales: int = 2) -> dict:
    dec = _dec(decimales)
    p, c = to_decimal(precio, "precio"), to_decimal(costo, "costo")
    return _out(_div(p - c, p, "precio") * 100, dec, "Margen % = (precio - costo) / precio x 100")


@_calc
def markup(precio: Any, costo: Any, decimales: int = 2) -> dict:
    dec = _dec(decimales)
    p, c = to_decimal(precio, "precio"), to_decimal(costo, "costo")
    return _out(_div(p - c, c, "costo") * 100, dec, "Markup % = (precio - costo) / costo x 100")


@_calc
def punto_equilibrio_unidades(costos_fijos: Any, precio: Any, costo_variable: Any, decimales: int = 2) -> dict:
    dec = _dec(decimales)
    f = to_decimal(costos_fijos, "costos_fijos")
    p = to_decimal(precio, "precio")
    v = to_decimal(costo_variable, "costo_variable")
    if f < 0:
        raise ValueError("'costos_fijos' no puede ser negativo.")
    contrib = p - v
    if contrib <= 0:
        raise ValueError("El precio debe ser mayor que el costo variable (margen de contribucion > 0).")
    exacto = f / contrib
    enteras = exacto.to_integral_value(rounding=ROUND_CEILING)
    return _out(exacto, dec, "Unidades = costos_fijos / (precio - costo_variable)",
                unidades_enteras=format(enteras, "f"))


@_calc
def cambio_porcentual(valor_anterior: Any, valor_nuevo: Any, decimales: int = 2) -> dict:
    dec = _dec(decimales)
    a, n = to_decimal(valor_anterior, "valor_anterior"), to_decimal(valor_nuevo, "valor_nuevo")
    return _out(_div(n - a, abs(a), "valor_anterior") * 100, dec,
                "Cambio % = (nuevo - anterior) / |anterior| x 100")


@_calc
def interes_compuesto(principal: Any, tasa: Any, periodos: Any, decimales: int = 2) -> dict:
    """``tasa`` is a percentage per period (5 = 5 %)."""
    dec = _dec(decimales)
    p, r, n = to_decimal(principal, "principal"), to_decimal(tasa, "tasa"), to_decimal(periodos, "periodos")
    _check_periodos(n)
    monto = p * _factor(r) ** n
    return _out(monto, dec, "Monto = principal x (1 + tasa/100) ^ periodos", interes=_fmt(monto - p, dec))


@_calc
def cagr(valor_inicial: Any, valor_final: Any, periodos: Any, decimales: int = 2) -> dict:
    dec = _dec(decimales)
    vi = to_decimal(valor_inicial, "valor_inicial")
    vf = to_decimal(valor_final, "valor_final")
    n = to_decimal(periodos, "periodos")
    if vi <= 0 or vf <= 0:
        raise ValueError("CAGR requiere valores inicial y final mayores que 0.")
    if n <= 0:
        raise ValueError("'periodos' debe ser mayor que 0.")
    if n < Decimal("0.01") or n > MAX_EXPONENTE:
        raise ValueError(f"'periodos' fuera de rango: debe estar entre 0.01 y {MAX_EXPONENTE}.")
    return _out(((vf / vi) ** (1 / n) - 1) * 100, dec,
                "CAGR % = ((final / inicial) ^ (1 / periodos) - 1) x 100")


@_calc
def valor_presente(valor_futuro: Any, tasa: Any, periodos: Any, decimales: int = 2) -> dict:
    dec = _dec(decimales)
    vf, r, n = to_decimal(valor_futuro, "valor_futuro"), to_decimal(tasa, "tasa"), to_decimal(periodos, "periodos")
    _check_periodos(n)
    return _out(vf / _factor(r) ** n, dec, "VP = VF / (1 + tasa/100) ^ periodos")


@_calc
def valor_futuro(valor_presente: Any, tasa: Any, periodos: Any, decimales: int = 2) -> dict:
    dec = _dec(decimales)
    vp, r, n = to_decimal(valor_presente, "valor_presente"), to_decimal(tasa, "tasa"), to_decimal(periodos, "periodos")
    _check_periodos(n)
    return _out(vp * _factor(r) ** n, dec, "VF = VP x (1 + tasa/100) ^ periodos")


@_calc
def van(tasa: Any, flujos: Sequence[Any], decimales: int = 2) -> dict:
    """Net present value; ``flujos[0]`` happens at t=0 (not discounted)."""
    dec = _dec(decimales)
    r = to_decimal(tasa, "tasa") / 100
    fl = _lista(flujos, "flujos")
    return _out(_npv(r, fl), dec, "VAN = suma(flujo_t / (1 + tasa/100)^t), t desde 0")


@_calc
def tir(flujos: Sequence[Any], decimales: int = 2) -> dict:
    """IRR (%) by bisection on the rate range (-99.99 %, 100000 %)."""
    dec = _dec(decimales)
    fl = _lista(flujos, "flujos")
    lo, hi = Decimal("-0.9999"), Decimal(1000)
    f_lo, f_hi = _npv(lo, fl), _npv(hi, fl)
    if f_lo == 0:
        return _out(lo * 100, dec, "TIR por biseccion (VAN = 0)")
    if f_hi == 0:
        return _out(hi * 100, dec, "TIR por biseccion (VAN = 0)")
    if (f_lo > 0) == (f_hi > 0):
        raise ValueError("No hay cambio de signo en el VAN: la TIR no existe en el rango "
                         "(se necesitan flujos positivos y negativos).")
    for _ in range(400):
        mid = (lo + hi) / 2
        f_mid = _npv(mid, fl)
        if f_mid == 0:
            lo = hi = mid
            break
        if (f_mid > 0) == (f_lo > 0):
            lo, f_lo = mid, f_mid
        else:
            hi = mid
        if hi - lo < Decimal("1e-20"):
            break
    return _out((lo + hi) / 2 * 100, dec, "TIR por biseccion (tasa donde VAN = 0)")


@_calc
def cac(gasto: Any, clientes: Any, decimales: int = 2) -> dict:
    dec = _dec(decimales)
    g, c = to_decimal(gasto, "gasto"), to_decimal(clientes, "clientes")
    if g < 0:
        raise ValueError("'gasto' no puede ser negativo.")
    if c <= 0:
        raise ValueError("'clientes' debe ser mayor que 0.")
    return _out(_div(g, c, "clientes"), dec, "CAC = gasto / clientes nuevos")


@_calc
def ltv(ingreso_promedio: Any, margen_bruto: Any, churn: Any, decimales: int = 2) -> dict:
    """``margen_bruto`` and ``churn`` are percentages (80 = 80 %); churn per period of the income."""
    dec = _dec(decimales)
    i = to_decimal(ingreso_promedio, "ingreso_promedio")
    m = to_decimal(margen_bruto, "margen_bruto")
    ch = to_decimal(churn, "churn")
    if ch <= 0:
        raise ValueError("'churn' debe ser mayor que 0.")
    return _out(i * (m / 100) / (ch / 100), dec, "LTV = ingreso_promedio x margen_bruto% / churn%")


@_calc
def cpm(costo: Any, impresiones: Any, decimales: int = 2) -> dict:
    dec = _dec(decimales)
    c, i = to_decimal(costo, "costo"), to_decimal(impresiones, "impresiones")
    if c < 0:
        raise ValueError("'costo' no puede ser negativo.")
    if i <= 0:
        raise ValueError("'impresiones' debe ser mayor que 0.")
    return _out(_div(c, i, "impresiones") * 1000, dec, "CPM = costo / impresiones x 1000")


@_calc
def rpm(ingreso: Any, vistas: Any, decimales: int = 2) -> dict:
    dec = _dec(decimales)
    g, v = to_decimal(ingreso, "ingreso"), to_decimal(vistas, "vistas")
    if g < 0:
        raise ValueError("'ingreso' no puede ser negativo.")
    if v <= 0:
        raise ValueError("'vistas' debe ser mayor que 0.")
    return _out(_div(g, v, "vistas") * 1000, dec, "RPM = ingreso / vistas x 1000")


@_calc
def tasa_engagement(interacciones: Any, base: Any, decimales: int = 2) -> dict:
    dec = _dec(decimales)
    i, b = to_decimal(interacciones, "interacciones"), to_decimal(base, "base")
    if i < 0:
        raise ValueError("'interacciones' no puede ser negativo.")
    if b <= 0:
        raise ValueError("'base' debe ser mayor que 0.")
    return _out(_div(i, b, "base") * 100, dec, "Engagement % = interacciones / base (vistas o seguidores) x 100")


@_calc
def tasa_conversion(conversiones: Any, visitas: Any, decimales: int = 2) -> dict:
    dec = _dec(decimales)
    c, v = to_decimal(conversiones, "conversiones"), to_decimal(visitas, "visitas")
    if c < 0:
        raise ValueError("'conversiones' no puede ser negativo.")
    if v <= 0:
        raise ValueError("'visitas' debe ser mayor que 0.")
    return _out(_div(c, v, "visitas") * 100, dec, "Conversion % = conversiones / visitas x 100")


# --------------------------------------------------------------------------
# KDP (rates change over time: parameters are inputs; verify in KDP)
# --------------------------------------------------------------------------
@_calc
def regalias_ebook_kdp(precio: Any, tamano_mb: Any, plan: str = "70",
                       costo_entrega_por_mb: Any = "0.15", decimales: int = 2) -> dict:
    """Ebook royalty. Plan 70: (precio - tamano_mb x costo_entrega) x 0.70; plan 35: precio x 0.35."""
    dec = _dec(decimales)
    p = to_decimal(precio, "precio")
    mb = to_decimal(tamano_mb, "tamano_mb")
    ce = to_decimal(costo_entrega_por_mb, "costo_entrega_por_mb")
    if p < 0 or mb < 0 or ce < 0:
        raise ValueError("precio, tamano_mb y costo_entrega_por_mb no pueden ser negativos.")
    plan = str(plan).strip()
    adv: list[str] = [NOTA_KDP]
    if plan == "70":
        reg = (p - mb * ce) * Decimal("0.70")
        formula = "Regalia = (precio - tamano_mb x costo_entrega_por_mb) x 0.70"
        if not (Decimal("2.99") <= p <= Decimal("9.99")):
            adv.append("Precio fuera del rango 2.99-9.99 USD del plan 70%: podria no aplicar (verificar en KDP).")
    elif plan == "35":
        reg = p * Decimal("0.35")
        formula = "Regalia = precio x 0.35"
    else:
        raise ValueError("'plan' debe ser '70' o '35'.")
    if reg < 0:
        adv.append("La regalia es negativa.")
    return _out(reg, dec, formula, advertencias=adv)


@_calc
def regalias_tapa_blanda_kdp(precio: Any, costo_impresion: Any, tasa: Any = "0.60", decimales: int = 2) -> dict:
    """Paperback royalty = precio x tasa - costo_impresion (tasa as fraction, default 0.60)."""
    dec = _dec(decimales)
    p = to_decimal(precio, "precio")
    ci = to_decimal(costo_impresion, "costo_impresion")
    t = to_decimal(tasa, "tasa")
    if p < 0 or ci < 0 or not (0 <= t <= 1):
        raise ValueError("precio y costo_impresion >= 0; tasa entre 0 y 1.")
    reg = p * t - ci
    adv = [NOTA_KDP]
    if reg < 0:
        adv.append("La regalia es negativa: el precio no cubre el costo de impresion.")
    return _out(reg, dec, "Regalia = precio x tasa - costo_impresion", advertencias=adv)


# --------------------------------------------------------------------------
# FX and business rule
# --------------------------------------------------------------------------
@_calc
def convertir_moneda(monto: Any, tasa: Any, decimales: int = 2) -> dict:
    """monto x tasa. The rate is always supplied by the user (never fetched)."""
    dec = _dec(decimales)
    m, t = to_decimal(monto, "monto"), to_decimal(tasa, "tasa")
    if t <= 0:
        raise ValueError("'tasa' debe ser mayor que 0.")
    return _out(m * t, dec, "Convertido = monto x tasa (unidades de destino por 1 de origen)")


@_calc
def regla_reinversion(neto_semanal: Any, umbral: Any = 20, decimales: int = 2) -> dict:
    """Weekly net: base = min(max(neto, 0), umbral); reinversion = max(neto - umbral, 0)."""
    dec = _dec(decimales)
    n, u = to_decimal(neto_semanal, "neto_semanal"), to_decimal(umbral, "umbral")
    if u < 0:
        raise ValueError("'umbral' no puede ser negativo.")
    base = min(max(n, Decimal(0)), u)
    rein = max(n - u, Decimal(0))
    rein_fmt = _fmt(rein, dec)
    return {
        "resultado": rein_fmt,
        "base": _fmt(base, dec),
        "reinversion": rein_fmt,
        "formula": "base = min(max(neto, 0), umbral); reinversion = max(neto - umbral, 0)",
    }


TOOLS = [
    sumar, restar, multiplicar, dividir, potencia, raiz_cuadrada, log10, evaluar_expresion,
    roi, margen, markup, punto_equilibrio_unidades, cambio_porcentual, interes_compuesto, cagr,
    valor_presente, valor_futuro, van, tir, cac, ltv, cpm, rpm, tasa_engagement, tasa_conversion,
    regalias_ebook_kdp, regalias_tapa_blanda_kdp, convertir_moneda, regla_reinversion,
]
