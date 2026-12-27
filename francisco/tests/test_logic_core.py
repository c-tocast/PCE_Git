import collections
import itertools
import json
import os
import random
import subprocess
import sys
from pathlib import Path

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


# ----------------------------------------------------------------------------
# Rendimiento, fuzz contra fuerza bruta y determinismo
# ----------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[2]
ABC = "abcdefghijklmnopqrst"


def _isolated(func, *args, seed=None):
    """Ejecuta L.<func>(*args) en otro proceso: un cuelgue falla a los 10 s sin bloquear la suite."""
    code = (
        "import json, sys, time\n"
        "from francisco import logic_core as L\n"
        "name, args = json.load(sys.stdin)\n"
        "t = time.perf_counter()\n"
        "res = getattr(L, name)(*args)\n"
        "print(json.dumps([res, time.perf_counter() - t]))\n"
    )
    env = None if seed is None else {**os.environ, "PYTHONHASHSEED": seed}
    p = subprocess.run([sys.executable, "-c", code], input=json.dumps([func, args]), capture_output=True,
                       text=True, cwd=ROOT, env=env, timeout=10, check=True)
    return json.loads(p.stdout)


def _rotated(chains, size):
    atoms = ABC[:size]
    return " <-> ".join("(" + " <-> ".join(atoms[k:] + atoms[:k]) + ")" for k in range(chains))


def _solutions(nodes, atoms):
    """Asignaciones que cumplen todos los nodos, en orden binario (el atomo k es el bit k)."""
    for combo in itertools.product([False, True], repeat=len(atoms)):
        env = dict(zip(atoms, combo[::-1]))
        if all(L.evaluate(n, env) for n in nodes):
            yield env


def _first(nodes, atoms):
    return next(_solutions(nodes, atoms), None)


def _atoms(nodes):
    return sorted(set().union(*[L.atoms_of(n) for n in nodes]))


CHAINS = {
    "cadena10": " <-> ".join(ABC[:10]),
    "cadena12": " <-> ".join(ABC[:12]),
    "anidada3x6": _rotated(3, 6),
    "anidada2x8": _rotated(2, 8),
}


@pytest.mark.parametrize("formula", CHAINS.values(), ids=CHAINS)
@pytest.mark.parametrize("tool", ["consistencia", "validez_proposicional", "equivalencia"])
def test_iff_chains_finish_with_correct_result(tool, formula):
    node, a = L.parse(formula), L.parse("a")
    atoms = _atoms([node])
    if tool == "consistencia":
        res, _ = _isolated(tool, [formula])
        model = _first([node], atoms)
        assert res == {"consistente": model is not None, "modelo": model,
                       "nucleo_inconsistente": None if model is not None else [0]}
    elif tool == "validez_proposicional":
        res, _ = _isolated(tool, [formula], "a")
        counter = _first([node, ("not", a)], atoms)
        assert res["valido"] is (counter is None) and res["contraejemplo"] == counter
    else:
        res, _ = _isolated(tool, formula, "a")
        counter = _first([("not", ("iff", node, a))], atoms)
        assert res == {"equivalentes": counter is None, "contraejemplo": counter}


def test_equivalence_of_chain_and_its_reverse():
    res, _ = _isolated("equivalencia", " <-> ".join(ABC[:12]), " <-> ".join(ABC[:12][::-1]))
    assert res == {"equivalentes": True, "contraejemplo": None}


def test_verificar_reglas_worst_case_under_5_seconds():
    """20 reglas, 12 supuestos, 20 atomos, 12 conflictos; el nucleo necesita el ultimo supuesto."""
    def pad(base, k):
        text = f"({base})"
        for u in itertools.count():
            unit = f"&(~~~~~~~~{ABC[(k + u) % 20]}|~{ABC[(k + u) % 20]})"
            if len(text) + len(unit) > 61:
                return text
            text += unit

    reglas = [{"condicion": ABC[i % 18], "efecto": pad("s" if i % 2 == 0 else "t", i)} for i in range(20)]
    sups = [pad(f"{ABC[i]}|~{ABC[i]}", 20 + i) for i in range(11)] + [pad("~(s&t)", 31)]
    texts = [t for r in reglas for t in r.values()] + sups
    assert sum(map(len, texts)) <= L.MAX_RULE_CHARS
    assert len(_atoms([L.parse(t) for t in texts])) == L.MAX_RULE_ATOMS
    res, seconds = _isolated("verificar_reglas", reglas, sups)
    assert seconds < 5
    assert res["consistente_base"] is True and len(res["conflictos_solapamiento"]) == L.MAX_OVERLAP_CONFLICTS
    assert all(31 in c["nucleo"] for c in res["conflictos_solapamiento"])


def test_counterexample_is_the_same_across_processes():
    outs = [_isolated("equivalencia", "~(p1&p2&p3)", "~p1&~p2&~p3", seed=str(s))[0] for s in range(6)]
    assert outs == [{"equivalentes": False, "contraejemplo": {"p1": True, "p2": False, "p3": False}}] * 6


def test_empty_inputs_are_consistent():
    assert L.consistencia([]) == {"consistente": True, "modelo": {}, "nucleo_inconsistente": None}
    r = L.verificar_reglas([])
    assert r["consistente"] is True and r["consistente_base"] is True and r["modelo"] == {}


def _random_formula(r, atoms, depth):
    x = r.random()
    if depth <= 0 or x < 0.3:
        return r.choice(["", "", "~", "~~"]) + r.choice(atoms)
    if x < 0.42:
        return r.choice(["~", "~~~"]) + "(" + _random_formula(r, atoms, depth - 1) + ")"
    op = r.choice(["&", "|", "->", "<->"])
    s = f"{_random_formula(r, atoms, depth - 1)} {op} {_random_formula(r, atoms, depth - 1)}"
    return f"({s})" if r.random() < 0.7 else s


def _check_core(core, nodes, atoms, extra=()):
    assert core == sorted(set(core))
    assert _first([nodes[i] for i in core] + list(extra), atoms) is None
    for i in core:
        rest = [nodes[k] for k in core if k != i] + list(extra)
        assert not rest or _first(rest, atoms) is not None


def test_fuzz_four_tools_against_bruteforce():
    r = random.Random(20261227)
    seen = collections.Counter()

    def formula(atoms, depth):
        return _random_formula(r, atoms, depth)

    for case in range(2400):
        atoms = r.sample(["a", "b", "c", "d", "p_1", "q"], r.randint(1, 6))
        tool = case % 4
        if tool == 0:
            prem = [formula(atoms, r.randint(0, 2)) for _ in range(r.randint(0, 4))]
            concl = formula(atoms, r.randint(0, 2))
            nodes = [L.parse(p) for p in prem] + [("not", L.parse(concl))]
            counter = _first(nodes, _atoms(nodes))
            res = L.validez_proposicional(prem, concl)
            assert res["valido"] is (counter is None) and res["contraejemplo"] == counter, (prem, concl)
            seen["valido" if counter is None else "no_valido"] += 1
        elif tool == 1:
            forms = [formula(atoms, r.choice([0, 0, 1, 2])) for _ in range(r.randint(0, 9))]
            nodes = [L.parse(f) for f in forms]
            used = _atoms(nodes)
            model = _first(nodes, used)
            res = L.consistencia(forms)
            assert res["consistente"] is (model is not None) and res["modelo"] == model, forms
            if model is None:
                _check_core(res["nucleo_inconsistente"], nodes, used)
            else:
                assert res["nucleo_inconsistente"] is None
            seen["consistente" if model is not None else "inconsistente"] += 1
        elif tool == 2:
            a = formula(atoms, r.randint(0, 3))
            b = f"~~({a})" if r.random() < 0.3 else formula(atoms, r.randint(0, 3))
            na, nb = L.parse(a), L.parse(b)
            counter = _first([("not", ("iff", na, nb))], _atoms([na, nb]))
            res = L.equivalencia(a, b)
            assert res == {"equivalentes": counter is None, "contraejemplo": counter}, (a, b)
            seen["equivalentes" if counter is None else "distintas"] += 1
        else:
            if r.random() < 0.35:  # solapamientos con efectos opuestos
                reglas = [{"condicion": r.choice(["a", "b", "c", "d", "a & b", "~a"]),
                           "efecto": r.choice(["p_1", "~p_1", "q", "~q"])} for _ in range(r.randint(2, 14))]
                sups = r.choice([[], ["a -> ~b"], ["q | p_1"]])
            else:
                reglas = [{"condicion": r.choice(["", f"{atoms[0]} & ~{atoms[0]}", formula(atoms, 1),
                                                  formula(atoms, 1), formula(atoms, 0)]),
                           "efecto": formula(atoms, r.choice([0, 0, 1]))} for _ in range(r.randint(0, 6))]
                sups = [formula(atoms, 1) for _ in range(r.choice([0, 0, 1, 2]))]
            conds = [L.parse(x["condicion"]) if x["condicion"] else None for x in reglas]
            effs = [L.parse(x["efecto"]) for x in reglas]
            sup = [L.parse(s) for s in sups]
            base = [("imp", c, e) if c else e for c, e in zip(conds, effs)] + sup
            used = _atoms([c for c in conds if c] + effs + sup)
            model = _first(base, used)
            res = L.verificar_reglas(reglas, sups)
            assert res["consistente_base"] is (model is not None) and res["modelo"] == model, (reglas, sups)
            if model is None:
                _check_core(res["nucleo_inconsistente"], base, used)
                seen["base_inconsistente"] += 1
                continue
            dead = [i for i, c in enumerate(conds) if c and _first(base + [c], used) is None]
            pairs = [
                [i, j]
                for i, j in itertools.combinations(range(len(reglas)), 2)
                if conds[i] and conds[j] and i not in dead and j not in dead
                and _first(sup + [conds[i], conds[j]], used) is not None
                and _first(base + [conds[i], conds[j]], used) is None
            ][: L.MAX_OVERLAP_CONFLICTS]
            assert [x["regla"] for x in res["reglas_inactivables"]] == dead, (reglas, sups)
            assert [c["reglas"] for c in res["conflictos_solapamiento"]] == pairs, (reglas, sups)
            assert res["consistente"] is (not dead and not pairs) and res["nucleo_inconsistente"] is None
            for c in res["conflictos_solapamiento"]:
                _check_core(c["nucleo"], base, used, [conds[k] for k in c["reglas"]])
            seen["con_inactivables"] += bool(dead)
            seen["con_conflictos"] += bool(pairs)
            seen["reglas_consistentes"] += not dead and not pairs

    ramas = ("valido", "no_valido", "consistente", "inconsistente", "equivalentes", "distintas",
             "base_inconsistente", "con_inactivables", "con_conflictos", "reglas_consistentes")
    assert all(seen[k] >= 20 for k in ramas), seen
