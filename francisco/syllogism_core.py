"""Silogismos categoricos en forma estandar (A/E/I/O), interpretacion booleana (moderna)."""
from __future__ import annotations

import re
import unicodedata
from typing import Any

TIPOS = ("A", "E", "I", "O")
MAX_TERM = 100

# A: sujeto distribuido; E: ambos; I: ninguno; O: predicado
_DIST_SUJ = {"A": True, "E": True, "I": False, "O": False}
_DIST_PRED = {"A": False, "E": True, "I": False, "O": True}
_NEGATIVOS = {"E", "O"}
_UNIVERSALES = {"A", "E"}


def _norm(term: str) -> str:
    s = re.sub(r"\s+", " ", term.strip())
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
    return s.casefold()


def _stmt(d: Any, nombre: str) -> tuple[str, str, str]:
    if not isinstance(d, dict):
        raise ValueError(f"'{nombre}' debe ser un objeto con tipo, sujeto y predicado.")
    tipo = d.get("tipo")
    if not isinstance(tipo, str) or tipo.strip().upper() not in TIPOS:
        raise ValueError(f"'{nombre}.tipo' debe ser A, E, I u O.")
    out = []
    for campo in ("sujeto", "predicado"):
        v = d.get(campo)
        if not isinstance(v, str) or not v.strip():
            raise ValueError(f"'{nombre}.{campo}' debe ser un texto no vacio.")
        if len(v) > MAX_TERM:
            raise ValueError(f"'{nombre}.{campo}' excede {MAX_TERM} caracteres.")
        out.append(_norm(v))
    return tipo.strip().upper(), out[0], out[1]


def _figura(mayor: tuple, menor: tuple, medio: str) -> int | None:
    m_subj = mayor[1] == medio
    m_pred = mayor[2] == medio
    n_subj = menor[1] == medio
    n_pred = menor[2] == medio
    if m_subj and not m_pred and n_pred and not n_subj:
        return 1
    if m_pred and not m_subj and n_pred and not n_subj:
        return 2
    if m_subj and not m_pred and n_subj and not n_pred:
        return 3
    if m_pred and not m_subj and n_subj and not n_pred:
        return 4
    return None


# Reglas del libro (Bustamante, 2.3.5) por id de regla violada.
REGLAS_LIBRO = {
    "mas_de_tres_terminos": "S1",
    "estructura_invalida": "S1",
    "termino_medio_no_distribuido": "S2",
    "ilicito_mayor": "S3",
    "ilicito_menor": "S3",
    "premisas_negativas": "S4",
    "conclusion_negativa_sin_premisa_negativa": "S5",
    "premisa_negativa_conclusion_afirmativa": "S5",
    "falacia_existencial": "S6",
}


def _libro(violadas: list[str]) -> list[str]:
    return sorted({REGLAS_LIBRO[v] for v in violadas})


def silogismo(mayor: dict, menor: dict, conclusion: dict) -> dict:
    """Evalua un silogismo categorico. Conclusion: sujeto = termino menor, predicado = mayor."""
    pm = _stmt(mayor, "mayor")
    pn = _stmt(menor, "menor")
    cc = _stmt(conclusion, "conclusion")
    t_menor, t_mayor = cc[1], cc[2]
    terminos = {pm[1], pm[2], pn[1], pn[2], cc[1], cc[2]}
    if len(terminos) < 3:
        raise ValueError("Un silogismo necesita tres terminos distintos (menor, mayor y medio).")
    modo_fn = lambda a, b, c: a[0] + b[0] + c[0]  # noqa: E731
    if len(terminos) > 3:
        return {"valido": False, "modo": modo_fn(pm, pn, cc), "figura": None,
                "reglas_violadas": ["mas_de_tres_terminos"], "reglas_libro": ["S1"]}
    if t_menor == t_mayor:
        return {"valido": False, "modo": modo_fn(pm, pn, cc), "figura": None,
                "reglas_violadas": ["estructura_invalida"], "reglas_libro": ["S1"]}
    medio_set = terminos - {t_menor, t_mayor}
    if len(medio_set) != 1:
        return {"valido": False, "modo": modo_fn(pm, pn, cc), "figura": None,
                "reglas_violadas": ["estructura_invalida"], "reglas_libro": ["S1"]}
    medio = next(iter(medio_set))
    # Si las premisas vienen intercambiadas, se reordenan por el termino que contienen.
    if {pm[1], pm[2]} == {t_mayor, medio} and {pn[1], pn[2]} == {t_menor, medio}:
        pass
    elif {pn[1], pn[2]} == {t_mayor, medio} and {pm[1], pm[2]} == {t_menor, medio}:
        pm, pn = pn, pm
    else:
        return {"valido": False, "modo": modo_fn(pm, pn, cc), "figura": None,
                "reglas_violadas": ["estructura_invalida"], "reglas_libro": ["S1"]}
    figura = _figura(pm, pn, medio)
    violadas: list[str] = []

    def dist(stmt: tuple, term: str) -> bool:
        d = False
        if stmt[1] == term:
            d = d or _DIST_SUJ[stmt[0]]
        if stmt[2] == term:
            d = d or _DIST_PRED[stmt[0]]
        return d

    if not (dist(pm, medio) or dist(pn, medio)):
        violadas.append("termino_medio_no_distribuido")
    if dist(cc, t_mayor) and not dist(pm, t_mayor):
        violadas.append("ilicito_mayor")
    if dist(cc, t_menor) and not dist(pn, t_menor):
        violadas.append("ilicito_menor")
    negativas = (pm[0] in _NEGATIVOS) + (pn[0] in _NEGATIVOS)
    if negativas == 2:
        violadas.append("premisas_negativas")
    if negativas == 0 and cc[0] in _NEGATIVOS:
        violadas.append("conclusion_negativa_sin_premisa_negativa")
    if negativas >= 1 and cc[0] not in _NEGATIVOS:
        violadas.append("premisa_negativa_conclusion_afirmativa")
    if pm[0] in _UNIVERSALES and pn[0] in _UNIVERSALES and cc[0] not in _UNIVERSALES:
        violadas.append("falacia_existencial")
    return {"valido": not violadas, "modo": modo_fn(pm, pn, cc), "figura": figura,
            "reglas_violadas": violadas, "reglas_libro": _libro(violadas)}
