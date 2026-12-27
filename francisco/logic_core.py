"""Logica proposicional determinista (sin LLM, sin eval/exec).

Sintaxis ASCII: atomos ``[a-z][a-z0-9_]*``, ``~`` (no), ``&`` (y), ``|`` (o),
``->`` (si... entonces, asocia a la derecha), ``<->`` (si y solo si), parentesis.
Precedencia: ``~`` > ``&`` > ``|`` > ``->`` > ``<->``.
"""
from __future__ import annotations

import itertools
import re
from typing import Any

MAX_CHARS = 500
MAX_ATOMS = 12
MAX_TABLE_ATOMS = 6
MAX_FORMULAS = 40
MAX_DEPTH = 64

MAX_RULES = 20
MAX_RULE_ASSUMPTIONS = 12
MAX_RULE_ATOMS = 20
MAX_RULE_CHARS = 2000
MAX_OVERLAP_CONFLICTS = 12

# AST: ("atom", name) | ("not", a) | ("and", a, b) | ("or", a, b) | ("imp", a, b) | ("iff", a, b)
Node = tuple

_TOKEN_RE = re.compile(r"\s*(<->|->|[~&|()]|[a-z][a-z0-9_]*)")


def tokenize(text: str) -> list[str]:
    if not isinstance(text, str):
        raise ValueError("La formula debe ser texto.")
    if not text.strip():
        raise ValueError("La formula esta vacia.")
    if len(text) > MAX_CHARS:
        raise ValueError(f"La formula excede {MAX_CHARS} caracteres.")
    tokens: list[str] = []
    pos = 0
    n = len(text)
    paren_depth = 0
    while pos < n:
        if text[pos:].strip() == "":
            break
        m = _TOKEN_RE.match(text, pos)
        if not m:
            bad = text[pos:].lstrip()[:1]
            hint = " (los atomos van en minuscula: a-z, 0-9, _)" if bad.isalpha() else ""
            raise ValueError(f"Caracter no valido {bad!r} en la formula{hint}.")
        tok = m.group(1)
        if tok == "(":
            paren_depth += 1
            if paren_depth > MAX_DEPTH:
                raise ValueError(f"La formula excede la profundidad maxima de anidamiento ({MAX_DEPTH}).")
        elif tok == ")":
            paren_depth = max(0, paren_depth - 1)
        tokens.append(tok)
        pos = m.end()
    return tokens


class _Parser:
    def __init__(self, tokens: list[str]) -> None:
        self.t = tokens
        self.i = 0
        self.depth = 0

    def _push(self) -> None:
        self.depth += 1
        if self.depth > MAX_DEPTH:
            raise ValueError(f"La formula excede la profundidad maxima de anidamiento ({MAX_DEPTH}).")

    def peek(self) -> str | None:
        return self.t[self.i] if self.i < len(self.t) else None

    def take(self) -> str:
        tok = self.t[self.i]
        self.i += 1
        return tok

    def parse(self) -> Node:
        node = self.iff()
        if self.peek() is not None:
            raise ValueError(f"Sintaxis invalida: sobra {self.peek()!r}.")
        return node

    def iff(self) -> Node:
        left = self.imp()
        while self.peek() == "<->":
            self.take()
            left = ("iff", left, self.imp())
        return left

    def imp(self) -> Node:
        left = self.or_()
        if self.peek() == "->":
            self.take()
            self._push()
            try:
                return ("imp", left, self.imp())  # asocia a la derecha
            finally:
                self.depth -= 1
        return left

    def or_(self) -> Node:
        left = self.and_()
        while self.peek() == "|":
            self.take()
            left = ("or", left, self.and_())
        return left

    def and_(self) -> Node:
        left = self.not_()
        while self.peek() == "&":
            self.take()
            left = ("and", left, self.not_())
        return left

    def not_(self) -> Node:
        tok = self.peek()
        if tok == "~":
            self.take()
            self._push()
            try:
                return ("not", self.not_())
            finally:
                self.depth -= 1
        if tok == "(":
            self.take()
            self._push()
            try:
                node = self.iff()
            finally:
                self.depth -= 1
            if self.peek() != ")":
                raise ValueError("Falta cerrar un parentesis.")
            self.take()
            return node
        if tok is not None and re.fullmatch(r"[a-z][a-z0-9_]*", tok):
            self.take()
            return ("atom", tok)
        if tok is None:
            raise ValueError("La formula termina de forma inesperada.")
        raise ValueError(f"Sintaxis invalida: no se esperaba {tok!r}.")


def parse(text: str) -> Node:
    """Parsea una formula ASCII a un AST."""
    return _Parser(tokenize(text)).parse()


def atoms_of(node: Node, acc: set[str] | None = None) -> set[str]:
    acc = set() if acc is None else acc
    if node[0] == "atom":
        acc.add(node[1])
    else:
        for child in node[1:]:
            atoms_of(child, acc)
    return acc


def to_text(node: Node, parent: int = 0) -> str:
    """Impresion canonica (con parentesis minimos segun precedencia)."""
    kind = node[0]
    if kind == "atom":
        return node[1]
    if kind == "not":
        return "~" + to_text(node[1], 5)
    prec = {"and": 4, "or": 3, "imp": 2, "iff": 1}[kind]
    op = {"and": " & ", "or": " | ", "imp": " -> ", "iff": " <-> "}[kind]
    # hijos con misma precedencia llevan parentesis salvo el lado asociativo natural
    left = to_text(node[1], prec + (1 if kind in ("imp", "iff") else 0))
    right = to_text(node[2], prec + (0 if kind == "imp" else 1))
    s = left + op + right
    return f"({s})" if prec < parent else s


# Tabla de verdad comprimida: con n atomos ordenados, cada formula es un entero de 2^n bits.
# El bit i es su valor en la asignacion i, donde el atomo k vale (i >> k) & 1.
def _atom_masks(atoms: list[str]) -> tuple[dict[str, int], int]:
    """Tabla de cada atomo y la tabla "todo verdadero"."""
    size = 1 << len(atoms)
    masks: dict[str, int] = {}
    for k, name in enumerate(atoms):
        width = 2 << k
        mask = ((1 << (1 << k)) - 1) << (1 << k)
        while width < size:  # duplicar el patron hasta cubrir las 2^n asignaciones
            mask |= mask << width
            width *= 2
        masks[name] = mask
    return masks, (1 << size) - 1


def _table(node: Node, masks: dict[str, int], full: int) -> int:
    kind = node[0]
    if kind == "atom":
        return masks[node[1]]
    if kind == "not":
        return full ^ _table(node[1], masks, full)
    a, b = _table(node[1], masks, full), _table(node[2], masks, full)
    if kind == "and":
        return a & b
    if kind == "or":
        return a | b
    if kind == "imp":
        return (full ^ a) | b
    return full ^ a ^ b


def _conj(tables: list[int], full: int) -> int:
    """Conjuncion de tablas; la vacia es "todo verdadero" (nunca insatisfacible)."""
    for t in tables:
        full &= t
    return full


def evaluate(node: Node, env: dict[str, bool]) -> bool:
    kind = node[0]
    if kind == "atom":
        return env[node[1]]
    if kind == "not":
        return not evaluate(node[1], env)
    a, b = evaluate(node[1], env), evaluate(node[2], env)
    if kind == "and":
        return a and b
    if kind == "or":
        return a or b
    if kind == "imp":
        return (not a) or b
    return a == b


def _check_total_chars(formulas: list[str]) -> None:
    total = sum(len(f) for f in formulas)
    if total > MAX_CHARS:
        raise ValueError(f"El total de caracteres por llamada excede {MAX_CHARS} (hay {total}).")


def _parse_many(formulas: list[str], nombre: str) -> list[Node]:
    if not isinstance(formulas, list) or not all(isinstance(f, str) for f in formulas):
        raise ValueError(f"'{nombre}' debe ser una lista de textos.")
    if len(formulas) > MAX_FORMULAS:
        raise ValueError(f"Maximo {MAX_FORMULAS} formulas por llamada.")
    _check_total_chars(formulas)
    nodes = []
    for idx, f in enumerate(formulas):
        try:
            nodes.append(parse(f))
        except ValueError as exc:
            raise ValueError(f"{nombre}[{idx}]: {exc}") from None
    return nodes


def _check_atoms(nodes: list[Node], limit: int = MAX_ATOMS) -> list[str]:
    acc: set[str] = set()
    for n in nodes:
        atoms_of(n, acc)
    if len(acc) > limit:
        raise ValueError(f"Maximo {limit} atomos distintos por llamada (hay {len(acc)}).")
    return sorted(acc)


def _model(table: int, atoms: list[str]) -> dict[str, bool]:
    """Modelo completo: la primera asignacion que satisface la tabla (distinta de 0)."""
    i = (table & -table).bit_length() - 1
    return {a: bool((i >> k) & 1) for k, a in enumerate(atoms)}


# ----------------------------------------------------------------------------
# Esquemas clasicos
# ----------------------------------------------------------------------------
def _strip_dn(n: Node) -> Node:
    """Elimina dobles negaciones externas (~~x -> x)."""
    while n[0] == "not" and n[1][0] == "not":
        n = n[1][1]
    return n


def _same(x: Node, y: Node) -> bool:
    return _strip_dn(x) == _strip_dn(y)


def _is_neg(x: Node, y: Node) -> bool:
    """True si x es la negacion de y tras normalizar doble negacion."""
    return _strip_dn(x) == _strip_dn(("not", y))


def detect_form(premises: list[Node], conclusion: Node) -> str | None:
    """Reconoce por estructura los 6 esquemas clasicos de 2 premisas."""
    if len(premises) != 2:
        return None
    for p1, p2 in (premises, premises[::-1]):
        if p1[0] == "imp":
            a, b = p1[1], p1[2]
            if _same(p2, a) and _same(conclusion, b):
                return "modus_ponens"
            if _is_neg(p2, b) and _is_neg(conclusion, a):
                return "modus_tollens"
            if _same(p2, b) and _same(conclusion, a):
                return "afirmacion_del_consecuente"
            if _is_neg(p2, a) and _is_neg(conclusion, b):
                return "negacion_del_antecedente"
            if (
                p2[0] == "imp"
                and _same(p2[1], b)
                and conclusion[0] == "imp"
                and _same(conclusion[1], a)
                and _same(conclusion[2], p2[2])
            ):
                return "silogismo_hipotetico"
        if p1[0] == "or":
            a, b = p1[1], p1[2]
            if (_is_neg(p2, a) and _same(conclusion, b)) or (_is_neg(p2, b) and _same(conclusion, a)):
                return "silogismo_disyuntivo"
    return None


# ----------------------------------------------------------------------------
# Herramientas
# ----------------------------------------------------------------------------
def validez_proposicional(premisas: list[str], conclusion: str) -> dict:
    """Valido si premisas & ~conclusion es insatisfacible."""
    if not isinstance(premisas, list) or not all(isinstance(f, str) for f in premisas):
        raise ValueError("'premisas' debe ser una lista de textos.")
    if not isinstance(conclusion, str):
        raise ValueError("'conclusion' debe ser texto.")
    _check_total_chars([*premisas, conclusion])
    prem = _parse_many(premisas, "premisas")
    (concl,) = _parse_many([conclusion], "conclusion")
    atoms = _check_atoms(prem + [concl])
    masks, full = _atom_masks(atoms)
    sat = _conj([_table(p, masks, full) for p in prem], full) & (full ^ _table(concl, masks, full))
    forma = ", ".join(to_text(p) for p in prem) + (" " if prem else "") + "|- " + to_text(concl)
    nombre = detect_form(prem, concl)
    if not sat:
        return {"valido": True, "contraejemplo": None, "forma": forma, "nombre_forma": nombre}
    model = _model(sat, atoms)
    return {"valido": False, "contraejemplo": model, "forma": forma, "nombre_forma": nombre}


def _deletion_mus(tables: list[int], full: int, extra: int | None = None) -> list[int]:
    """MUS por eliminacion: indices minimos de ``tables`` cuya conjuncion (con ``extra``) es insatisfacible."""
    core = list(range(len(tables)))
    start = full if extra is None else extra
    for idx in list(core):
        trial = [i for i in core if i != idx]
        if not _conj([tables[i] for i in trial], start):
            core = trial
    return sorted(core)


def consistencia(formulas: list[str]) -> dict:
    nodes = _parse_many(formulas, "formulas")
    atoms = _check_atoms(nodes)
    masks, full = _atom_masks(atoms)
    tables = [_table(n, masks, full) for n in nodes]
    sat = _conj(tables, full)
    if sat:
        return {"consistente": True, "modelo": _model(sat, atoms), "nucleo_inconsistente": None}
    return {"consistente": False, "modelo": None, "nucleo_inconsistente": _deletion_mus(tables, full)}


def _parse_rule_entry(idx: int, raw: Any) -> tuple[str, str, str]:
    if not isinstance(raw, dict):
        raise ValueError(f"reglas[{idx}] debe ser un diccionario.")
    eff = raw.get("efecto")
    if not isinstance(eff, str) or not eff.strip():
        raise ValueError(f"reglas[{idx}].efecto debe ser un texto no vacio.")
    cond = raw.get("condicion", "")
    if not isinstance(cond, str):
        raise ValueError(f"reglas[{idx}].condicion debe ser un texto.")
    texto = raw.get("texto", "")
    if not isinstance(texto, str):
        raise ValueError(f"reglas[{idx}].texto debe ser un texto.")
    return cond, eff, texto


def _parse_field(text: str, label: str) -> Node:
    try:
        return parse(text)
    except ValueError as exc:
        raise ValueError(f"{label}: {exc}") from None


def verificar_reglas(reglas: list[dict], supuestos: list[str] | None = None) -> dict:
    """Verifica consistencia base, activabilidad y solapamiento de condiciones entre reglas."""
    if not isinstance(reglas, list):
        raise ValueError("'reglas' debe ser una lista de diccionarios.")
    if len(reglas) > MAX_RULES:
        raise ValueError(f"Maximo {MAX_RULES} reglas por llamada.")
    if supuestos is not None:
        if not isinstance(supuestos, list) or not all(isinstance(s, str) and s.strip() for s in supuestos):
            raise ValueError("'supuestos' debe ser None o una lista de textos no vacios.")
        if len(supuestos) > MAX_RULE_ASSUMPTIONS:
            raise ValueError(f"Maximo {MAX_RULE_ASSUMPTIONS} supuestos por llamada.")
        sup_list = supuestos
    else:
        sup_list = []

    parsed_inputs = [_parse_rule_entry(idx, r) for idx, r in enumerate(reglas)]
    total_chars = sum(len(c) + len(e) for c, e, _ in parsed_inputs) + sum(len(s) for s in sup_list)
    if total_chars > MAX_RULE_CHARS:
        raise ValueError(f"El total de caracteres en reglas y supuestos excede {MAX_RULE_CHARS} (hay {total_chars}).")

    cond_txt: list[str] = []
    texto_list: list[str] = []
    cond_nodes: list[Node | None] = []
    eff_nodes: list[Node] = []
    all_nodes: list[Node] = []
    for idx, (cond, eff, texto) in enumerate(parsed_inputs):
        c_clean = cond.strip()
        cond_txt.append(c_clean)
        texto_list.append(texto.strip())
        if c_clean:
            cn = _parse_field(cond, f"reglas[{idx}].condicion")
            cond_nodes.append(cn)
            all_nodes.append(cn)
        else:
            cond_nodes.append(None)
        en = _parse_field(eff, f"reglas[{idx}].efecto")
        eff_nodes.append(en)
        all_nodes.append(en)

    sup_nodes: list[Node] = []
    for idx, s in enumerate(sup_list):
        sn = _parse_field(s, f"supuestos[{idx}]")
        sup_nodes.append(sn)
        all_nodes.append(sn)

    atoms = _check_atoms(all_nodes, limit=MAX_RULE_ATOMS)

    masks, full = _atom_masks(atoms)
    cond_tab: list[int | None] = []
    rule_tab: list[int] = []
    for cn, en in zip(cond_nodes, eff_nodes):
        et = _table(en, masks, full)
        if cn is not None:
            ct = _table(cn, masks, full)
            cond_tab.append(ct)
            rule_tab.append((full ^ ct) | et)
        else:
            cond_tab.append(None)
            rule_tab.append(et)
    sup_tab = [_table(sn, masks, full) for sn in sup_nodes]
    base_all = [*rule_tab, *sup_tab]
    base = _conj(base_all, full)
    sup = _conj(sup_tab, full)

    # Check 1: consistencia base del conjunto completo (reglas + supuestos)
    if not base:
        return {
            "consistente": False,
            "consistente_base": False,
            "nucleo_inconsistente": _deletion_mus(base_all, full),
            "conflictos_solapamiento": [],
            "reglas_inactivables": [],
            "modelo": None,
        }

    # Check 2: reglas condicionales que nunca pueden activarse
    inactivables: list[dict[str, Any]] = []
    inactivables_idx: set[int] = set()
    for i, ct in enumerate(cond_tab):
        if ct is not None and not base & ct:
            inactivables.append({"regla": i, "condicion": cond_txt[i], "texto": texto_list[i]})
            inactivables_idx.add(i)

    # Check 3: solapamiento de condiciones activables cuya conjuncion contradice reglas/supuestos
    conflictos: list[dict[str, Any]] = []
    n_rules = len(cond_tab)
    for i in range(n_rules):
        if cond_tab[i] is None or i in inactivables_idx:
            continue
        for j in range(i + 1, n_rules):
            if len(conflictos) >= MAX_OVERLAP_CONFLICTS:
                break
            if cond_tab[j] is None or j in inactivables_idx:
                continue
            both = cond_tab[i] & cond_tab[j]
            if not sup & both:
                continue
            if not base & both:
                core_ij = _deletion_mus(base_all, full, both)
                conflictos.append({
                    "reglas": [i, j],
                    "escenario": f"({cond_txt[i]}) & ({cond_txt[j]})",
                    "textos": [texto_list[i], texto_list[j]],
                    "nucleo": core_ij,
                })
        if len(conflictos) >= MAX_OVERLAP_CONFLICTS:
            break

    return {
        "consistente": not conflictos and not inactivables,
        "consistente_base": True,
        "nucleo_inconsistente": None,
        "conflictos_solapamiento": conflictos,
        "reglas_inactivables": inactivables,
        "modelo": _model(base, atoms),
    }


def tabla_verdad(formula: str) -> dict:
    node = parse(formula)
    atoms = _check_atoms([node], MAX_TABLE_ATOMS)
    filas = []
    values = []
    for combo in itertools.product([True, False], repeat=len(atoms)):
        env = dict(zip(atoms, combo))
        res = evaluate(node, env)
        values.append(res)
        filas.append({"valores": env, "resultado": res})
    if all(values):
        clas = "tautologia"
    elif not any(values):
        clas = "contradiccion"
    else:
        clas = "contingencia"
    return {"atomos": atoms, "filas": filas, "clasificacion": clas}


def equivalencia(a: str, b: str) -> dict:
    if not isinstance(a, str) or not isinstance(b, str):
        raise ValueError("La formula debe ser texto.")
    _check_total_chars([a, b])
    na, nb = parse(a), parse(b)
    atoms = _check_atoms([na, nb])
    masks, full = _atom_masks(atoms)
    sat = _table(na, masks, full) ^ _table(nb, masks, full)
    if not sat:
        return {"equivalentes": True, "contraejemplo": None}
    return {"equivalentes": False, "contraejemplo": _model(sat, atoms)}
