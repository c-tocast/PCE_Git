"""Auditor determinista post-composición para prompts persistentes (XML y partes)."""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

_SUBJECT_WORD_RE = re.compile(r"\b(?:subject|asunto)\b", re.I)
_MANDATORY_CUE_RE = re.compile(
    r"\b(?:create|include|add|must|always|all|requires?|crear|incluir|añadir|siempre|tod[oa]s?|obligatori[oa]s?)\b",
    re.I,
)
_EMAIL_SALUTATION_RE = re.compile(r"\b(?:Dear|Estimad[oa]s?|Hola)\b", re.I)
_EMAIL_CLOSING_RE = re.compile(
    r"\b(?:best|kind|warm)\s+regards\b|\b(?:saludos|atentamente)\b",
    re.I,
)
_LIVE_CHAT_RE = re.compile(r"\b(?:live\s+chat|chat\s+en\s+vivo)\b", re.I)
_HAS_SUBJECT_RE = re.compile(r"(?im)^(?:Subject|Asunto)\s*:")
_NO_INVENT_RE = re.compile(
    r"\b(?:never|do\s+not|don't|no)\b[^.\n]{0,45}\b(?:add|invent|suggest|fabricate|agregar|añadir|inventar)\b",
    re.I,
)
_SALUTATION_LINE_RE = re.compile(r"(?im)^\s*(?:Dear|Estimad[oa]s?)\s+([^\s,\n:;!?]+)")
_PROPER_NAME_RE = re.compile(r"^[A-ZÁÉÍÓÚÑ][a-zA-ZÁÉÍÓÚÑáéíóúñ-]+$")
_CONDITIONAL_CUE_RE = re.compile(r"\b(?:if|when|si|cuando)\b", re.I)
_COND_SALUTATION_RE = re.compile(r"\b(?:Dear|Estimad[oa]s?)\s+([a-zA-ZÁÉÍÓÚÑáéíóúñ-]+)", re.I)
_QUOTED_PHRASE_RE = re.compile(r"""(?<!\w)(['"])([^'"\n]{4,40})\1(?!\w)""")
_PHRASE_START_RE = re.compile(r"^(?:Dear|Estimad|Hola|Subject|Asunto)\b", re.I)
_OPENING_RULE_RE = re.compile(
    r"\b(?:always\s+(?:start|begin|open)|siempre\s+(?:iniciar|empezar|comenzar))\b",
    re.I,
)
_PRECEDENCE_CUE_RE = re.compile(
    r"\b(?:unless|except|overrides?|precedence|priority|prioridad|salvo|excepto|prevalece)\b",
    re.I,
)
_TONE_OVERRIDE_RE = re.compile(
    r"\b(?:not\s+(?:that\s+)?friendly|no\s+amigable|firm,?\s+professional|threatening|dismissive|"
    r"firme\s+y\s+profesional|amenazante|despectiv[oa])\b",
    re.I,
)
_TONE_COND_RE = re.compile(r"\b(?:if|when|unless|mode|amber|ámbar|red|si|cuando|salvo|modo|rojo)\b", re.I)
_FRIENDLY_CMD_RE = re.compile(r"\b(?:friendly|empathetic|amigable|empátic[oa]|empatic[oa])\b", re.I)
_OVERRIDE_MENTION_RE = re.compile(
    r"\b(?:overrides?|exception|except|unless|amber|ámbar|red|rojo|threatening|dismissive|"
    r"excepto|salvo|excepción|excepcion|prevalece)\b",
    re.I,
)

_GENERIC_RECIPIENTS = frozenset({
    "customer", "client", "user", "sir", "madam", "team", "all", "colleague",
    "cliente", "usuario", "equipo", "todos", "señor", "señora", "senor", "senora",
})
_PARTNER_GROUP = frozenset({"partner", "supplier", "provider", "socio", "proveedor"})
_COND_STOPWORDS = frozenset({
    "if", "when", "the", "a", "an", "is", "are", "to", "for", "of", "in", "on", "with", "email", "emails",
    "recipient", "user", "client", "customer", "always", "start", "begin", "open", "use", "write", "dear",
    "si", "cuando", "el", "la", "los", "las", "un", "una", "es", "son", "para", "de", "en", "con", "correo",
    "destinatario", "usuario", "cliente", "siempre", "iniciar", "empezar", "comenzar", "usar", "escribir",
    "estimado", "estimada", "or", "and", "o", "y",
})


@dataclass
class AuditIssue:
    code: str
    section: str
    detail: str
    example_index: int | None = None


@dataclass
class AuditReport:
    ok: bool
    xml_balanced: bool
    constraint_first: bool
    few_shot_consistent: bool
    cross_section_consistent: bool
    issues: list[AuditIssue] = field(default_factory=list)
    invalid_example_indices: list[int] = field(default_factory=list)


def _extract_conditional_salutations(constraints: list[str]) -> dict[str, set[str]]:
    """Extrae saludos condicionales (p. ej. 'Dear partner') y sus palabras disparadoras."""
    mapping: dict[str, set[str]] = {}
    for rule in constraints:
        if not _CONDITIONAL_CUE_RE.search(rule):
            continue
        m_sal = _COND_SALUTATION_RE.search(rule)
        if not m_sal:
            continue
        sal_word = m_sal.group(1).strip().lower()
        if not sal_word or sal_word in _GENERIC_RECIPIENTS:
            continue
        words = {w.lower() for w in re.findall(r"[a-zA-ZÁÉÍÓÚÑáéíóúñ-]+", rule)}
        if words & _PARTNER_GROUP or sal_word in _PARTNER_GROUP:
            triggers = set(_PARTNER_GROUP)
        else:
            clause = rule[:m_sal.start()]
            triggers = {
                w.lower()
                for w in re.findall(r"[a-zA-ZÁÉÍÓÚÑáéíóúñ-]+", clause)
                if len(w) >= 3 and w.lower() not in _COND_STOPWORDS
            }
            triggers.add(sal_word)
        mapping.setdefault(sal_word, set()).update(triggers)
    return mapping


def _extract_quoted_literals(constraints: list[str]) -> list[str]:
    literals: list[str] = []
    seen: set[str] = set()
    for rule in constraints:
        for _, phrase in _QUOTED_PHRASE_RE.findall(rule):
            if any(ch in phrase for ch in "([{<"):
                continue
            if not (" " in phrase or "," in phrase or ":" in phrase or _PHRASE_START_RE.search(phrase)):
                continue
            if phrase not in seen:
                seen.add(phrase)
                literals.append(phrase)
    return literals


def _contains_word(text: str, word: str) -> bool:
    return bool(re.search(rf"\b{re.escape(word)}\b", text, re.I))


def audit_persistent_parts(parts: dict, xml_text: str | None = None) -> AuditReport:
    """Audita coherencia XML, constraint-first, ejemplos few-shot y cruce de secciones."""
    issues: list[AuditIssue] = []

    if xml_text is not None:
        try:
            root = ET.fromstring(xml_text)
            xml_balanced = True
            order = [c.tag for c in root]
            constraint_first = "constraints" in order and all(
                order.index("constraints") < order.index(x)
                for x in ("context", "examples", "task")
                if x in order
            )
            if not constraint_first:
                issues.append(AuditIssue(
                    "constraint_first_violated",
                    "xml",
                    "<constraints> must precede <context>, <examples>, and <task>.",
                ))
        except ET.ParseError as exc:
            xml_balanced = False
            constraint_first = False
            issues.append(AuditIssue("xml_malformed", "xml", str(exc)))
    else:
        xml_balanced = True
        constraint_first = True

    constraints = [str(c).strip() for c in (parts.get("constraints") or []) if str(c).strip()]
    examples = parts.get("examples") or []
    task_val = parts.get("task") or []
    task_text = "\n".join(str(t) for t in task_val) if isinstance(task_val, list) else str(task_val)
    output_format = str(parts.get("output_format") or "")

    requires_subject = any(_SUBJECT_WORD_RE.search(c) and _MANDATORY_CUE_RE.search(c) for c in constraints)
    no_invent = any(_NO_INVENT_RE.search(c) for c in constraints)
    cond_salutations = _extract_conditional_salutations(constraints)
    quoted_literals = _extract_quoted_literals(constraints)

    for idx, ex in enumerate(examples):
        if not isinstance(ex, dict):
            issues.append(AuditIssue("example_empty", "examples", f"Example {idx} is not a mapping.", example_index=idx))
            continue
        inp = str(ex.get("input") or "")
        out = str(ex.get("output") or "")
        if not inp.strip() or not out.strip():
            issues.append(AuditIssue(
                "example_empty",
                "examples",
                f"Example {idx} has empty input or output.",
                example_index=idx,
            ))
            continue

        if requires_subject:
            looks_like_email = bool(_EMAIL_SALUTATION_RE.search(out) or _EMAIL_CLOSING_RE.search(out))
            is_live_chat = bool(_LIVE_CHAT_RE.search(inp))
            if looks_like_email and not is_live_chat and not _HAS_SUBJECT_RE.search(out):
                issues.append(AuditIssue(
                    "example_missing_subject",
                    "examples",
                    f"Example {idx} omits required Subject/Asunto line.",
                    example_index=idx,
                ))

        for m in _SALUTATION_LINE_RE.finditer(out):
            tok = m.group(1).strip(".,:;!?'\"")
            if not tok or tok[0] in "([{<" or tok[-1] in ")]}>":
                continue
            tok_lower = tok.lower()
            if tok_lower in cond_salutations:
                triggers = cond_salutations[tok_lower]
                if not any(_contains_word(inp, tr) for tr in triggers):
                    issues.append(AuditIssue(
                        "example_untriggered_salutation",
                        "examples",
                        f"Example {idx} uses conditional salutation '{tok}' without trigger in input.",
                        example_index=idx,
                    ))
            elif no_invent and _PROPER_NAME_RE.match(tok) and tok_lower not in _GENERIC_RECIPIENTS:
                if not _contains_word(inp, tok):
                    issues.append(AuditIssue(
                        "example_invented_recipient",
                        "examples",
                        f"Example {idx} addresses unprovided recipient '{tok}'.",
                        example_index=idx,
                    ))

        out_lower = out.lower()
        for lit in quoted_literals:
            if lit.lower() in out_lower and lit not in out:
                issues.append(AuditIssue(
                    "example_literal_mismatch",
                    "examples",
                    f"Example {idx} alters exact literal '{lit}'.",
                    example_index=idx,
                ))

    opening_rules = {re.sub(r"\s+", " ", c.lower()).strip() for c in constraints if _OPENING_RULE_RE.search(c)}
    has_precedence = any(_PRECEDENCE_CUE_RE.search(c) for c in constraints)
    if len(opening_rules) >= 2 and not has_precedence:
        issues.append(AuditIssue(
            "unranked_rule_overlap",
            "constraints",
            "Multiple opening/greeting rules lack explicit precedence or exception cues.",
        ))

    has_tone_override = any(_TONE_OVERRIDE_RE.search(c) and _TONE_COND_RE.search(c) for c in constraints)
    if has_tone_override:
        if _FRIENDLY_CMD_RE.search(task_text) and not _OVERRIDE_MENTION_RE.search(task_text):
            issues.append(AuditIssue(
                "cross_section_tone_conflict",
                "task",
                "<task> enforces friendly/empathetic tone unconditionally despite conditional override in <constraints>.",
            ))
        if _FRIENDLY_CMD_RE.search(output_format) and not _OVERRIDE_MENTION_RE.search(output_format):
            issues.append(AuditIssue(
                "cross_section_tone_conflict",
                "output_format",
                "<output_format> enforces friendly/empathetic tone unconditionally despite conditional override in <constraints>.",
            ))

    invalid_example_indices = sorted({iss.example_index for iss in issues if iss.example_index is not None})
    few_shot_consistent = len(invalid_example_indices) == 0
    cross_section_consistent = not any(i.section in ("constraints", "task", "output_format") for i in issues)
    ok = xml_balanced and constraint_first and few_shot_consistent and cross_section_consistent
    return AuditReport(
        ok=ok,
        xml_balanced=xml_balanced,
        constraint_first=constraint_first,
        few_shot_consistent=few_shot_consistent,
        cross_section_consistent=cross_section_consistent,
        issues=issues,
        invalid_example_indices=invalid_example_indices,
    )


def audit_persistent_xml(xml_text: str) -> AuditReport:
    """Parsea un prompt XML persistente y ejecuta la auditoría determinista completa."""
    raw = xml_text if isinstance(xml_text, str) else ""
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        return AuditReport(
            ok=False,
            xml_balanced=False,
            constraint_first=False,
            few_shot_consistent=True,
            cross_section_consistent=True,
            issues=[AuditIssue("xml_malformed", "xml", str(exc))],
            invalid_example_indices=[],
        )

    parts = {
        "role": (root.findtext("role") or "").strip(),
        "constraints": [
            (el.text or "").strip()
            for el in root.findall("./constraints/rule")
            if (el.text or "").strip()
        ],
        "context": (root.findtext("context") or "").strip(),
        "examples": [
            {
                "input": (ex.findtext("input") or "").strip(),
                "output": (ex.findtext("output") or "").strip(),
            }
            for ex in root.findall("./examples/example")
        ],
        "task": [
            line.strip()
            for line in (root.findtext("task") or "").splitlines()
            if line.strip()
        ],
        "output_format": (root.findtext("output_format") or "").strip(),
    }
    return audit_persistent_parts(parts, xml_text=raw)
