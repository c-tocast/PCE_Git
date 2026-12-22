import itertools

import pytest

from francisco import logic_core as L


def P(s):
    return L.to_text(L.parse(s))


def test_precedence_not_and_or_imp_iff():
    assert L.parse("~a & b") == ("and", ("not", ("atom", "a")), ("atom", "b"))
    assert L.parse("a | b & c") == ("or", ("atom", "a"), ("and", ("atom", "b"), ("atom", "c")))
    assert L.parse("a & b -> c | d")[0] == "imp"
    assert L.parse("a -> b <-> c")[0] == "iff"
    assert L.parse("a <-> b -> c") == ("iff", ("atom", "a"), ("imp", ("atom", "b"), ("atom", "c")))


def test_imp_right_associative():
    assert L.parse("a -> b -> c") == ("imp", ("atom", "a"), ("imp", ("atom", "b"), ("atom", "c")))
    assert P("(a -> b) -> c") == "(a -> b) -> c"
    assert P("a -> (b -> c)") == "a -> b -> c"


def test_and_or_left_associative():
    assert L.parse("a | b | c") == ("or", ("or", ("atom", "a"), ("atom", "b")), ("atom", "c"))


@pytest.mark.parametrize("bad", ["", "a &", "(a", "a b", "A -> b", "a => b", "a ->", "~", "a) ", "a $ b"])
def test_syntax_errors(bad):
    with pytest.raises(ValueError):
        L.parse(bad)


def test_limits():
    with pytest.raises(ValueError, match="500"):
        L.parse("a" + " | a" * 200)
    atoms = " & ".join(f"x{i}" for i in range(13))
    with pytest.raises(ValueError, match="12"):
        L.consistencia([atoms])
    with pytest.raises(ValueError, match="6"):
        L.tabla_verdad(" & ".join(f"x{i}" for i in range(7)))


def test_modus_ponens():
    r = L.validez_proposicional(["llueve -> mojado", "llueve"], "mojado")
    assert r["valido"] and r["contraejemplo"] is None and r["nombre_forma"] == "modus_ponens"


def test_modus_tollens():
    r = L.validez_proposicional(["p -> q", "~q"], "~p")
    assert r["valido"] and r["nombre_forma"] == "modus_tollens"


def test_afirmacion_consecuente():
    r = L.validez_proposicional(["p -> q", "q"], "p")
    assert not r["valido"] and r["nombre_forma"] == "afirmacion_del_consecuente"
    ce = r["contraejemplo"]
    assert ce == {"p": False, "q": True}


def test_negacion_antecedente():
    r = L.validez_proposicional(["p -> q", "~p"], "~q")
    assert not r["valido"] and r["nombre_forma"] == "negacion_del_antecedente"
    ce = r["contraejemplo"]
    assert ce["p"] is False and ce["q"] is True


def test_hipotetico_y_disyuntivo():
    r = L.validez_proposicional(["p -> q", "q -> r"], "p -> r")
    assert r["valido"] and r["nombre_forma"] == "silogismo_hipotetico"
    r = L.validez_proposicional(["p | q", "~p"], "q")
    assert r["valido"] and r["nombre_forma"] == "silogismo_disyuntivo"


def test_form_with_compound_subformulas_and_reordered_premises():
    r = L.validez_proposicional(["a & b", "(a & b) -> (c | d)"], "c | d")
    assert r["valido"] and r["nombre_forma"] == "modus_ponens"


def test_counterexample_is_real():
    prem = ["a | b", "c -> a"]
    r = L.validez_proposicional(prem, "c")
    assert not r["valido"]
    env = r["contraejemplo"]
    assert all(L.evaluate(L.parse(p), env) for p in prem) and not L.evaluate(L.parse("c"), env)


def test_validity_matches_bruteforce():
    cases = [(["p -> q", "q -> r", "p"], "r"), (["p | q"], "p"), (["p <-> q", "q"], "p"), ([], "p | ~p")]
    for prem, concl in cases:
        r = L.validez_proposicional(prem, concl)
        atoms = sorted(set().union(*[L.atoms_of(L.parse(f)) for f in prem + [concl]]))
        brute = all(
            (not all(L.evaluate(L.parse(p), dict(zip(atoms, v))) for p in prem))
            or L.evaluate(L.parse(concl), dict(zip(atoms, v)))
            for v in itertools.product([True, False], repeat=len(atoms))
        )
        assert r["valido"] == brute


def test_consistencia_ok_and_minimal_core():
    r = L.consistencia(["p -> q", "p"])
    assert r["consistente"] and r["modelo"] == {"p": True, "q": True}
    r = L.consistencia(["a | b", "p", "p -> q", "~q", "c"])
    assert not r["consistente"] and r["nucleo_inconsistente"] == [1, 2, 3]
    r = L.consistencia(["x", "~x"])
    assert r["nucleo_inconsistente"] == [0, 1]
    assert L.consistencia([])["consistente"]


def test_tabla_verdad():
    t = L.tabla_verdad("p | ~p")
    assert t["clasificacion"] == "tautologia" and len(t["filas"]) == 2
    assert L.tabla_verdad("p & ~p")["clasificacion"] == "contradiccion"
    t = L.tabla_verdad("p -> q")
    assert t["clasificacion"] == "contingencia" and t["atomos"] == ["p", "q"] and len(t["filas"]) == 4


def test_equivalencia():
    assert L.equivalencia("p -> q", "~p | q")["equivalentes"]
    assert L.equivalencia("~(p & q)", "~p | ~q")["equivalentes"]
    r = L.equivalencia("p -> q", "q -> p")
    assert not r["equivalentes"] and r["contraejemplo"]


def test_deep_nesting_raises_value_error_not_recursion_error():
    with pytest.raises(ValueError, match="profundidad"):
        L.parse("(" * 100 + "a" + ")" * 100)
    with pytest.raises(ValueError, match="profundidad"):
        L.parse("~" * 70 + "a")
    with pytest.raises(ValueError, match="profundidad"):
        L.parse("a -> " * 70 + "a")


def test_total_chars_limit_across_multiple_formulas():
    chunk = "a" + " | a" * 60  # 241 chars (< 500 individually)
    assert len(chunk) < L.MAX_CHARS
    with pytest.raises(ValueError, match="500"):
        L.validez_proposicional([chunk, chunk], chunk)
    big = "a" + " | a" * 70  # 281 chars each; 562 total > 500
    with pytest.raises(ValueError, match="500"):
        L.consistencia([big, big])
    with pytest.raises(ValueError, match="500"):
        L.equivalencia(big, big)


@pytest.mark.parametrize(
    "premises,conclusion,expected_valid,expected_form",
    [
        (["~l -> ~d", "l"], "d", False, "negacion_del_antecedente"),
        (["~p -> ~q", "q"], "p", True, "modus_tollens"),
        (["~p | q", "p"], "q", True, "silogismo_disyuntivo"),
        (["p | ~q", "q"], "p", True, "silogismo_disyuntivo"),
        (["p -> q", "~~p"], "q", True, "modus_ponens"),
        (["~p -> q", "~~~p"], "q", True, "modus_ponens"),
    ],
)
def test_detect_form_with_negated_and_double_negated_atoms(premises, conclusion, expected_valid, expected_form):
    r = L.validez_proposicional(premises, conclusion)
    assert r["valido"] is expected_valid
    assert r["nombre_forma"] == expected_form


def test_verificar_reglas_amber_email_overlap_and_repaired_precedence():
    unranked = [
        {"condicion": "email & ~chat", "efecto": "dear_name", "texto": "Always start emails with Dear (name)"},
        {"condicion": "partner", "efecto": "dear_partner", "texto": "If partner, start with Dear partner,"},
        {"condicion": "email", "efecto": "friendly & empathetic", "texto": "Keep a friendly, empathetic tone"},
        {"condicion": "amber", "efecto": "firm & ~friendly", "texto": "In AMBER mode, tone is firm and not friendly"},
    ]
    sups = ["~(dear_name & dear_partner)"]
    r = L.verificar_reglas(unranked, sups)
    assert r["consistente"] is False
    assert r["consistente_base"] is True
    assert r["reglas_inactivables"] == []
    pairs = {tuple(c["reglas"]) for c in r["conflictos_solapamiento"]}
    assert (0, 1) in pairs
    assert (2, 3) in pairs
    for conf in r["conflictos_solapamiento"]:
        assert conf["escenario"] and conf["textos"] and conf["nucleo"]

    repaired = [
        {"condicion": "email & ~chat & ~partner", "efecto": "dear_name", "texto": "Priority 2: Dear [Name]"},
        {"condicion": "partner", "efecto": "dear_partner", "texto": "Priority 1: Dear partner,"},
        {"condicion": "email & ~amber", "efecto": "friendly & empathetic", "texto": "Friendly unless AMBER"},
        {"condicion": "amber", "efecto": "firm & ~friendly", "texto": "AMBER override: firm, not friendly"},
    ]
    r_ok = L.verificar_reglas(repaired, sups)
    assert r_ok["consistente"] is True
    assert r_ok["consistente_base"] is True
    assert r_ok["conflictos_solapamiento"] == []
    assert r_ok["reglas_inactivables"] == []
    assert isinstance(r_ok["modelo"], dict)


def test_verificar_reglas_unactivatable_and_disjoint_conditions():
    r_inact = L.verificar_reglas([
        {"condicion": "", "efecto": "friendly", "texto": "Always friendly"},
        {"condicion": "amber", "efecto": "~friendly", "texto": "AMBER not friendly"},
    ])
    assert r_inact["consistente"] is False
    assert r_inact["consistente_base"] is True
    assert len(r_inact["reglas_inactivables"]) == 1
    assert r_inact["reglas_inactivables"][0]["regla"] == 1
    assert r_inact["reglas_inactivables"][0]["condicion"] == "amber"

    r_disjoint = L.verificar_reglas([
        {"condicion": "chat", "efecto": "short", "texto": "Chat is short"},
        {"condicion": "~chat", "efecto": "~short", "texto": "Non-chat is detailed"},
    ])
    assert r_disjoint["consistente"] is True
    assert r_disjoint["conflictos_solapamiento"] == []
    assert r_disjoint["reglas_inactivables"] == []


def test_verificar_reglas_limits_vs_consistencia():
    # 18 atoms and >500 total chars accepted by verificar_reglas
    long_rules = [
        {
            "condicion": f"c{i}",
            "efecto": f"e{i} & (e{i} | c{i}) & (e{i} | ~c{i}) & (e{i} | e{i}) & (e{i} | c{i}) & (e{i} | ~c{i})",
            "texto": f"Rule {i}",
        }
        for i in range(9)
    ]
    total_chars = sum(len(x["condicion"]) + len(x["efecto"]) for x in long_rules)
    assert total_chars > L.MAX_CHARS
    r = L.verificar_reglas(long_rules)
    assert r["consistente"] is True

    # >20 atoms rejected by verificar_reglas
    too_many_atoms = [{"condicion": "", "efecto": " & ".join(f"a{i}" for i in range(21)), "texto": "21 atoms"}]
    with pytest.raises(ValueError, match="20"):
        L.verificar_reglas(too_many_atoms)

    # >2000 total chars rejected by verificar_reglas
    fat_eff = "a" + " | a" * 100  # 401 chars each (< 500 individually)
    with pytest.raises(ValueError, match="2000"):
        L.verificar_reglas([{"condicion": "", "efecto": fat_eff, "texto": f"r{i}"} for i in range(6)])

    # consistencia() retains 12 atoms / 500 chars limits
    with pytest.raises(ValueError, match="12"):
        L.consistencia([" & ".join(f"x{i}" for i in range(13))])
    with pytest.raises(ValueError, match="500"):
        L.consistencia([fat_eff, fat_eff])
