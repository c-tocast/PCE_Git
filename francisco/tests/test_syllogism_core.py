import itertools

import pytest

from francisco.syllogism_core import silogismo

VALID = ["AAA-1", "EAE-1", "AII-1", "EIO-1", "EAE-2", "AEE-2", "EIO-2", "AOO-2",
         "IAI-3", "AII-3", "OAO-3", "EIO-3", "AEE-4", "IAI-4", "EIO-4"]


def build(mood, fig):
    # mayor: P/M, menor: S/M, conclusion S-P
    if fig == 1:
        ma, me = ("M", "P"), ("S", "M")
    elif fig == 2:
        ma, me = ("P", "M"), ("S", "M")
    elif fig == 3:
        ma, me = ("M", "P"), ("M", "S")
    else:
        ma, me = ("P", "M"), ("M", "S")
    d = lambda t, p: {"tipo": t, "sujeto": p[0], "predicado": p[1]}  # noqa: E731
    return d(mood[0], ma), d(mood[1], me), d(mood[2], ("S", "P"))


@pytest.mark.parametrize("form", VALID)
def test_fifteen_valid_forms(form):
    mood, fig = form.split("-")
    r = silogismo(*build(mood, int(fig)))
    assert r["valido"], r
    assert r["modo"] == mood and r["figura"] == int(fig) and r["reglas_violadas"] == []


def _semantic_valid(mood, fig):
    """Modelos de Venn: 8 regiones (S,P,M), cada una vacia o no."""
    def holds(t, a, b, reg):
        # reg: dict region(tuple S,P,M bits)->bool ocupada
        idx = {"S": 0, "P": 1, "M": 2}
        occ = [r for r, o in reg.items() if o]
        if t == "A":
            return all(not (r[idx[a]] and not r[idx[b]]) for r in occ)
        if t == "E":
            return all(not (r[idx[a]] and r[idx[b]]) for r in occ)
        if t == "I":
            return any(r[idx[a]] and r[idx[b]] for r in occ)
        return any(r[idx[a]] and not r[idx[b]] for r in occ)

    ma, me, co = build(mood, fig)
    regs = list(itertools.product([0, 1], repeat=3))
    for occ in itertools.product([False, True], repeat=8):
        reg = dict(zip(regs, occ))
        if holds(ma["tipo"], ma["sujeto"], ma["predicado"], reg) and holds(me["tipo"], me["sujeto"], me["predicado"], reg) \
                and not holds(co["tipo"], co["sujeto"], co["predicado"], reg):
            return False
    return True


def test_rules_match_semantics_for_all_256_forms():
    valid = []
    for fig in (1, 2, 3, 4):
        for mood in ("".join(m) for m in itertools.product("AEIO", repeat=3)):
            r = silogismo(*build(mood, fig))
            assert r["valido"] == _semantic_valid(mood, fig), (mood, fig, r)
            if r["valido"]:
                valid.append(f"{mood}-{fig}")
    assert sorted(valid) == sorted(VALID)


def test_invalid_examples_and_rules():
    r = silogismo(*build("AAA", 2))  # termino medio no distribuido
    assert not r["valido"] and "termino_medio_no_distribuido" in r["reglas_violadas"]
    r = silogismo(*build("AAI", 1))
    assert "falacia_existencial" in r["reglas_violadas"]
    r = silogismo(*build("EEE", 1))
    assert "premisas_negativas" in r["reglas_violadas"]
    r = silogismo(*build("AEA", 1))
    assert "premisa_negativa_conclusion_afirmativa" in r["reglas_violadas"]
    r = silogismo(*build("AAE", 1))
    assert "conclusion_negativa_sin_premisa_negativa" in r["reglas_violadas"]
    r = silogismo(*build("AAA", 3))
    assert "ilicito_menor" in r["reglas_violadas"]
    r = silogismo(*build("AEE", 1))
    assert r["reglas_violadas"] == ["ilicito_mayor"] and r["reglas_libro"] == ["S3"]
    r = silogismo(*build("EAE", 3))
    assert not r["valido"]


def test_ilicito_mayor():
    r = silogismo({"tipo": "A", "sujeto": "M", "predicado": "P"}, {"tipo": "E", "sujeto": "S", "predicado": "M"},
                  {"tipo": "E", "sujeto": "S", "predicado": "P"})
    assert "ilicito_mayor" in r["reglas_violadas"] and r["figura"] == 1


def test_four_terms_and_errors():
    r = silogismo({"tipo": "A", "sujeto": "gatos", "predicado": "felinos"},
                  {"tipo": "A", "sujeto": "lobos", "predicado": "caninos"},
                  {"tipo": "A", "sujeto": "lobos", "predicado": "felinos"})
    assert not r["valido"] and r["reglas_violadas"] == ["mas_de_tres_terminos"]
    with pytest.raises(ValueError):
        silogismo({"tipo": "X", "sujeto": "a", "predicado": "b"}, build("AAA", 1)[1], build("AAA", 1)[2])
    with pytest.raises(ValueError):
        silogismo({"tipo": "A", "sujeto": "", "predicado": "b"}, build("AAA", 1)[1], build("AAA", 1)[2])


def test_term_normalization_and_swapped_premises():
    ma, me, co = build("AAA", 1)
    r = silogismo(me, ma, co)
    assert r["valido"]
    ma["sujeto"] = "  m  "
    assert silogismo(ma, build("AAA", 1)[1], co)["valido"]


def test_diacritics_normalization():
    r = silogismo(
        {"tipo": "A", "sujeto": "Médico", "predicado": "profesional"},
        {"tipo": "A", "sujeto": "cirujano", "predicado": "medico"},
        {"tipo": "A", "sujeto": "Cirujano", "predicado": "Profesional"},
    )
    assert r["valido"] is True
    assert r["modo"] == "AAA" and r["figura"] == 1 and r["reglas_violadas"] == []


def test_structural_edge_cases_report_estructura_invalida():
    # S == P with 3 distinct terms overall -> estructura_invalida, not mas_de_tres_terminos
    r_same_sp = silogismo(
        {"tipo": "A", "sujeto": "M", "predicado": "N"},
        {"tipo": "A", "sujeto": "N", "predicado": "S"},
        {"tipo": "A", "sujeto": "S", "predicado": "S"},
    )
    assert r_same_sp["valido"] is False
    assert r_same_sp["figura"] is None
    assert r_same_sp["reglas_violadas"] == ["estructura_invalida"]
    assert r_same_sp["reglas_libro"] == ["S1"]

    # S and P both appear in the same premise -> estructura_invalida, not mas_de_tres_terminos
    r_sp_together = silogismo(
        {"tipo": "A", "sujeto": "S", "predicado": "P"},
        {"tipo": "A", "sujeto": "M", "predicado": "P"},
        {"tipo": "A", "sujeto": "S", "predicado": "P"},
    )
    assert r_sp_together["valido"] is False
    assert r_sp_together["figura"] is None
    assert r_sp_together["reglas_violadas"] == ["estructura_invalida"]
    assert r_sp_together["reglas_libro"] == ["S1"]
