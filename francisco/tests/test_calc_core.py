"""Tests for calc_core (hand-checked values)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from francisco import calc_core as c  # noqa: E402


def r(res):
    return res["resultado"]


# ---- basic ---------------------------------------------------------------
def test_sumar_exact_decimal():
    assert r(c.sumar([0.1, 0.2])) == "0.30"
    assert r(c.sumar(["1.005", 2], decimales=3)) == "3.005"


def test_restar_multiplicar():
    assert r(c.restar(10, "3.5")) == "6.50"
    assert r(c.multiplicar(3, "4.25")) == "12.75"


def test_dividir_and_rounding():
    assert r(c.dividir(1, 3, decimales=4)) == "0.3333"
    assert r(c.dividir(2, 3, decimales=2)) == "0.67"
    assert r(c.dividir(10, 4, decimales=0)) == "3"  # 2.5 -> 3 (HALF_UP)


def test_round_half_up():
    assert r(c.multiplicar("2.675", 1)) == "2.68"
    assert r(c.multiplicar("-2.675", 1)) == "-2.68"


def test_no_negative_zero():
    assert r(c.restar("0.001", "0.002")) == "0.00"


def test_dividir_by_zero():
    with pytest.raises(ValueError):
        c.dividir(1, 0)


def test_potencia_raiz_log():
    assert r(c.potencia(2, 10)) == "1024.00"
    assert r(c.potencia(2, -2, decimales=2)) == "0.25"
    assert r(c.raiz_cuadrada(144)) == "12.00"
    assert r(c.log10(1000)) == "3.00"
    with pytest.raises(ValueError):
        c.raiz_cuadrada(-1)
    with pytest.raises(ValueError):
        c.log10(0)
    with pytest.raises(ValueError):
        c.potencia(2, 101)
    with pytest.raises(ValueError):
        c.potencia(0, -1)


@pytest.mark.parametrize("bad", [True, False, float("nan"), float("inf"), "NaN", "Infinity", "abc", "", None, [1]])
def test_invalid_numbers_rejected(bad):
    with pytest.raises(ValueError):
        c.restar(bad, 1)


def test_invalid_decimales():
    for bad in (-1, 21, True, "2", 1.5):
        with pytest.raises(ValueError):
            c.sumar([1], decimales=bad)


def test_sumar_invalid_list():
    for bad in ("123", [], None):
        with pytest.raises(ValueError):
            c.sumar(bad)


# ---- safe evaluator --------------------------------------------------------
def test_evaluar_expresion_ok():
    assert r(c.evaluar_expresion("1 + 2 * 3")) == "7.00"
    assert r(c.evaluar_expresion("(1 + 2) * 3")) == "9.00"
    assert r(c.evaluar_expresion("-2 ** 2")) == "-4.00"
    assert r(c.evaluar_expresion("10 % 3")) == "1.00"
    assert r(c.evaluar_expresion("0.1 + 0.2")) == "0.30"
    assert r(c.evaluar_expresion("2 ** 0.5", decimales=4)) == "1.4142"
    assert r(c.evaluar_expresion("7 / 2", decimales=1)) == "3.5"


@pytest.mark.parametrize("expr", [
    "__import__('os').system('echo hi')",
    "abs(-1)",
    "x + 1",
    "'a' * 3",
    "True + 1",
    "[1, 2]",
    "1 if 1 else 2",
    "(lambda: 1)()",
    "1 < 2",
    "2 ** 101",
    "2 ** -101",
    "9 ** 9 ** 9",
    "1 / 0",
    "5 % 0",
    "0 ** -1",
    "",
    "   ",
    "1 +",
    "1j",
    "(" * 150 + "1" + ")" * 150,
    "1" * 201,
    "1 // 2",
    "5 @ 3",
    "~1",
    "1e999",
])
def test_evaluar_expresion_rejected(expr):
    with pytest.raises(ValueError):
        c.evaluar_expresion(expr)


def test_evaluar_expresion_non_string():
    with pytest.raises(ValueError):
        c.evaluar_expresion(123)  # type: ignore[arg-type]


# ---- finance / marketing ---------------------------------------------------
def test_roi_margen_markup():
    assert r(c.roi(50, 200)) == "25.00"
    assert r(c.roi(-50, 200)) == "-25.00"
    assert r(c.margen(100, 60)) == "40.00"
    assert r(c.markup(100, 60)) == "66.67"
    with pytest.raises(ValueError):
        c.roi(1, 0)
    with pytest.raises(ValueError):
        c.margen(0, 1)
    with pytest.raises(ValueError):
        c.markup(1, 0)


def test_punto_equilibrio():
    res = c.punto_equilibrio_unidades(1000, 50, 30)
    assert r(res) == "50.00" and res["unidades_enteras"] == "50"
    res = c.punto_equilibrio_unidades(1000, 50, 35)
    assert r(res) == "66.67" and res["unidades_enteras"] == "67"
    with pytest.raises(ValueError):
        c.punto_equilibrio_unidades(1000, 30, 30)


def test_cambio_porcentual():
    assert r(c.cambio_porcentual(80, 100)) == "25.00"
    assert r(c.cambio_porcentual(100, 80)) == "-20.00"
    with pytest.raises(ValueError):
        c.cambio_porcentual(0, 5)


def test_interes_compuesto_cagr():
    res = c.interes_compuesto(1000, 5, 2)
    assert r(res) == "1102.50" and res["interes"] == "102.50"
    assert r(c.cagr(100, 121, 2)) == "10.00"
    with pytest.raises(ValueError):
        c.cagr(0, 10, 2)
    with pytest.raises(ValueError):
        c.cagr(10, 20, 0)
    with pytest.raises(ValueError):
        c.interes_compuesto(100, -100, 2)


def test_vp_vf():
    assert r(c.valor_presente(110, 10, 1)) == "100.00"
    assert r(c.valor_futuro(100, 10, 2)) == "121.00"


def test_van():
    assert r(c.van(10, [-100, 110])) == "0.00"
    # -100 + 60/1.1 + 60/1.21 = 4.1322...
    assert r(c.van(10, [-100, 60, 60])) == "4.13"
    with pytest.raises(ValueError):
        c.van(10, [])
    with pytest.raises(ValueError):
        c.van(-100, [1, 2])


def test_tir():
    assert r(c.tir([-100, 110])) == "10.00"
    assert r(c.tir([-100, 60, 60])) == "13.07"
    assert r(c.tir([-1000, 0, 0, 1331], decimales=2)) == "10.00"
    with pytest.raises(ValueError):
        c.tir([100, 100])
    with pytest.raises(ValueError):
        c.tir([-100, -50])


def test_marketing_metrics():
    assert r(c.cac(1000, 20)) == "50.00"
    assert r(c.ltv(50, 80, 5)) == "800.00"
    assert r(c.cpm(50, 10000)) == "5.00"
    assert r(c.rpm(10, 5000)) == "2.00"
    assert r(c.tasa_engagement(250, 10000)) == "2.50"
    assert r(c.tasa_conversion(5, 200)) == "2.50"
    for fn, args in [(c.cac, (1, 0)), (c.ltv, (1, 50, 0)), (c.cpm, (1, 0)), (c.rpm, (1, 0)),
                     (c.tasa_engagement, (1, 0)), (c.tasa_conversion, (1, 0))]:
        with pytest.raises(ValueError):
            fn(*args)


# ---- KDP --------------------------------------------------------------------
def test_ebook_70():
    res = c.regalias_ebook_kdp(4.99, 1, "70")
    # (4.99 - 0.15) * 0.70 = 3.388
    assert r(res) == "3.39"
    assert len(res["advertencias"]) == 1  # only the "verificar en KDP" note
    assert "verificar en KDP" in res["advertencias"][0]


def test_ebook_70_price_out_of_range_warns():
    res = c.regalias_ebook_kdp(1.99, 1, "70")
    assert any("2.99-9.99" in a for a in res["advertencias"])
    res = c.regalias_ebook_kdp(12.99, 1, "70")
    assert any("2.99-9.99" in a for a in res["advertencias"])


def test_ebook_35():
    res = c.regalias_ebook_kdp(1.99, 5, "35")
    assert r(res) == "0.70"  # 0.6965 -> 0.70
    assert not any("2.99-9.99" in a for a in res["advertencias"])


def test_ebook_invalid_plan():
    with pytest.raises(ValueError):
        c.regalias_ebook_kdp(4.99, 1, "50")


def test_tapa_blanda():
    res = c.regalias_tapa_blanda_kdp(12.99, 4.5)
    assert r(res) == "3.29"  # 7.794 - 4.5
    res = c.regalias_tapa_blanda_kdp(5, 4)
    assert r(res) == "-1.00"
    assert any("negativa" in a for a in res["advertencias"])
    with pytest.raises(ValueError):
        c.regalias_tapa_blanda_kdp(10, 3, tasa=2)


# ---- FX / rule ---------------------------------------------------------------
def test_convertir_moneda():
    assert r(c.convertir_moneda(100000, "0.00025")) == "25.00"
    assert r(c.convertir_moneda(10, 4000)) == "40000.00"
    with pytest.raises(ValueError):
        c.convertir_moneda(10, 0)


def test_regla_reinversion():
    res35 = c.regla_reinversion(35)
    assert res35["base"] == "20.00"
    assert res35["reinversion"] == "15.00"
    assert res35["resultado"] == res35["reinversion"] == "15.00"
    res12 = c.regla_reinversion(12.5)
    assert res12["base"] == "12.50"
    assert res12["reinversion"] == "0.00"
    assert res12["resultado"] == "0.00"
    res_neg = c.regla_reinversion(-5)
    assert res_neg["base"] == "0.00"
    assert res_neg["reinversion"] == "0.00"
    assert res_neg["resultado"] == "0.00"
    res_u = c.regla_reinversion(50, umbral=30)
    assert res_u["reinversion"] == "20.00" and res_u["resultado"] == "20.00"
    with pytest.raises(ValueError):
        c.regla_reinversion(10, umbral=-1)


def test_bounded_periodos_and_cagr():
    for fn in (c.interes_compuesto, c.valor_presente, c.valor_futuro):
        with pytest.raises(ValueError, match="periodos"):
            fn(100, 5, 101)
        with pytest.raises(ValueError, match="periodos"):
            fn(100, 5, -101)
    with pytest.raises(ValueError, match="periodos"):
        c.cagr(100, 200, "0.001")
    with pytest.raises(ValueError, match="periodos"):
        c.cagr(100, 200, 101)


def test_large_finite_potencia_formats_cleanly():
    res = c.potencia(10, 27, decimales=2)
    assert res["resultado"] == "1000000000000000000000000000.00"


@pytest.mark.parametrize(
    "fn,args",
    [
        (c.punto_equilibrio_unidades, (-1, 50, 30)),
        (c.cac, (-10, 5)),
        (c.cac, (10, -5)),
        (c.cpm, (-10, 1000)),
        (c.cpm, (10, -1000)),
        (c.rpm, (-10, 1000)),
        (c.rpm, (10, -1000)),
        (c.tasa_engagement, (-1, 100)),
        (c.tasa_engagement, (1, -100)),
        (c.tasa_conversion, (-1, 100)),
        (c.tasa_conversion, (1, -100)),
    ],
)
def test_negative_fixed_costs_and_marketing_counts_rejected(fn, args):
    with pytest.raises(ValueError):
        fn(*args)


def test_all_tools_registered_have_names():
    names = [f.__name__ for f in c.TOOLS]
    assert len(names) == len(set(names)) == 29
