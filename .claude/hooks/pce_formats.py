"""Detect and parse persistent agentic prompts (YAML, JSON, Markdown +/- frontmatter) into PCE canonical parts."""
from __future__ import annotations

import json
import re
from typing import Any

import yaml

MAX_BYTES = 64 * 1024
SECTIONS = ("role", "constraints", "context", "examples", "task", "output_format", "compiler_integrity_check")
_REQUIRED = ("role", "constraints", "task", "output_format", "compiler_integrity_check")

_ALIASES = {
    "role": "role", "rol": "role",
    "constraints": "constraints", "restricciones": "constraints",
    "context": "context", "contexto": "context",
    "examples": "examples", "ejemplos": "examples",
    "task": "task", "tarea": "task",
    "output format": "output_format", "formato de salida": "output_format",
    "compiler integrity check": "compiler_integrity_check",
    "verificación de integridad": "compiler_integrity_check",
    "verificacion de integridad": "compiler_integrity_check",
}
_H2_RE = re.compile(r"^##[ \t]+(.+?)[ \t]*#*[ \t]*$")
_H3_RE = re.compile(r"^###[ \t]+")
_ITEM_RE = re.compile(r"^\s*(?:[-*]|\d+\.)\s+(.*\S)\s*$")
_MARKER_RE = re.compile(r"^\s*(?:\*\*)?(input|entrada|output|salida)(?::\*\*|\*\*:|:)\s*(.*)$", re.I)
_INTEGRITY_RE = re.compile(r"few_shot_consistent\s*:\s*(true|false)\b", re.I)
_FENCE_RE = re.compile(r"\A```(json|yaml|yml)[ \t]*\r?\n(.*?)\r?\n```[ \t]*\Z", re.S | re.I)
_YAML_KEY_RE = re.compile(r"^(?:%s)\s*:" % "|".join(SECTIONS), re.M | re.I)
_ANY_HEADING_RE = re.compile(r"^#{1,6}[ \t]+(.+?)[ \t]*#*[ \t]*$")


def _lower_keys(data: dict) -> dict | None:
    """Normalize string keys to lowercase; None if that collapses two keys."""
    out = {k.lower() if isinstance(k, str) else k: v for k, v in data.items()}
    return out if len(out) == len(data) else None


class _NoAliasLoader(yaml.SafeLoader):
    """SafeLoader that rejects anchors and aliases."""

    def compose_node(self, parent, index):
        ev = self.peek_event()
        if isinstance(ev, yaml.AliasEvent) or getattr(ev, "anchor", None):
            raise yaml.YAMLError("YAML anchors/aliases are not allowed.")
        return super().compose_node(parent, index)


def _yaml_load(text: str) -> Any:
    return yaml.load(text, Loader=_NoAliasLoader)  # noqa: S506 - safe subclass


def _unfence(text: str) -> tuple[str, str | None]:
    m = _FENCE_RE.match(text.strip())
    return (m.group(2), m.group(1).lower()) if m else (text, None)


def _split_frontmatter(text: str) -> tuple[str | None, str]:
    lines = text.lstrip("﻿").splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return "\n".join(lines[1:i]), "\n".join(lines[i + 1:])
    return None, text


def _heading_section(line: str) -> str | None:
    m = _H2_RE.match(line)
    return _ALIASES.get(m.group(1).strip().lower()) if m else None


def detect_format(text: str) -> str:
    """Return xml|md_frontmatter|json|yaml|markdown|transient (oversize input routes to the parser to be rejected)."""
    if len(text.encode("utf-8", "replace")) > MAX_BYTES:
        return "markdown"
    if re.search(r"<prompt", text, re.I):
        return "xml"
    stripped = text.strip()
    if stripped.startswith("---") and stripped.splitlines()[0].strip() == "---":
        return "md_frontmatter"
    body, fence = _unfence(text)
    if fence == "json" or body.strip().startswith("{"):
        try:
            if isinstance(json.loads(body), dict):
                return "json"
        except ValueError:
            if fence == "json" or body.strip().startswith("{"):
                return "json"  # malformed JSON-looking document: parser will reject it
    try:
        data = _yaml_load(body)
    except yaml.YAMLError:
        data = None
        if _YAML_KEY_RE.search(body):
            return "yaml"  # malformed YAML with canonical keys: parser will reject it
    if isinstance(data, dict) and any(isinstance(k, str) and k.lower() in SECTIONS for k in data):
        return "yaml"
    for ln in text.splitlines():  # canonical heading at any level -> structured (mapping still needs level 2)
        m = _ANY_HEADING_RE.match(ln)
        if m and _ALIASES.get(m.group(1).strip().lower()):
            return "markdown"
    return "transient"


def _markdown_to_data(body: str) -> tuple[dict[str, Any] | None, str | None]:
    chunks: dict[str, list[str]] = {}
    cur: str | None = None
    for line in body.splitlines():
        sec = _heading_section(line)
        if sec:
            if sec in chunks:
                return None, f"Duplicate section '{sec}'."
            chunks[sec] = []
            cur = sec
        elif _H2_RE.match(line):
            cur = None  # unknown level-2 heading: its text belongs to no canonical section
        elif cur is not None:
            chunks[cur].append(line)

    data: dict[str, Any] = {}
    for sec, lines in chunks.items():
        text = "\n".join(lines).strip()
        if sec == "constraints":
            items: list[str] = []
            for ln in lines:
                m = _ITEM_RE.match(ln)
                if m:
                    items.append(m.group(1))
                elif ln.strip() and items and not _H3_RE.match(ln) and ln[:1] in " \t":
                    items[-1] += " " + ln.strip()
            data[sec] = items
        elif sec == "examples":
            exs: list[dict[str, str]] = []
            key = None
            for ln in lines:
                if _H3_RE.match(ln):
                    exs.append({})
                    key = None
                    continue
                m = _MARKER_RE.match(ln)
                if m and exs:
                    key = "input" if m.group(1).lower() in ("input", "entrada") else "output"
                    exs[-1][key] = m.group(2)
                elif exs and key:
                    exs[-1][key] += "\n" + ln
            if text and not exs:
                return None, "Examples section needs '### ' subsections with Input:/Output: markers."
            data[sec] = [{k: v.strip() for k, v in e.items()} for e in exs]
        elif sec == "compiler_integrity_check":
            m = _INTEGRITY_RE.search(text)
            if not m:
                return None, "Missing 'few_shot_consistent: true|false' in the integrity section."
            data[sec] = {"few_shot_consistent": m.group(1).lower() == "true"}
        else:
            data[sec] = text
    return data, None


def _validate(data: dict[str, Any]) -> tuple[dict[str, Any] | None, bool | None, str | None]:
    for k in _REQUIRED:
        if k not in data:
            return None, None, f"Missing required section '{k}'."
    for k in ("role", "output_format"):
        if not isinstance(data[k], str) or not data[k].strip():
            return None, None, f"'{k}' must be a non-empty string."
    task = data["task"]
    if isinstance(task, list):
        task = [t for t in task if isinstance(t, str) and t.strip()] if all(isinstance(t, str) for t in task) else []
    if not (isinstance(task, list) and task) and not (isinstance(task, str) and task.strip()):
        return None, None, "'task' must be a non-empty string or list of strings."
    cons = data["constraints"]
    if not (isinstance(cons, list) and cons and all(isinstance(c, str) and c.strip() for c in cons)):
        return None, None, "'constraints' must be a non-empty list of non-empty strings."
    ctx = data.get("context", "")
    if ctx is None:
        ctx = ""
    if not isinstance(ctx, str):
        return None, None, "'context' must be a string."
    exs = data.get("examples") or []
    if not isinstance(exs, list) or len(exs) > 3 or not all(isinstance(e, dict) for e in exs):
        return None, None, "'examples' must be a list of at most 3 mappings with input/output."
    integ = data["compiler_integrity_check"]
    if not isinstance(integ, dict) or not isinstance(integ.get("few_shot_consistent"), bool):
        return None, None, "'compiler_integrity_check' must be a mapping with boolean few_shot_consistent."
    parts = {
        "role": data["role"], "constraints": cons, "context": ctx, "examples": exs,
        "task": task, "output_format": data["output_format"],
    }
    return parts, integ["few_shot_consistent"], None


def parse_persistent(text: str, fmt: str) -> tuple[dict | None, list[str], bool | None, str | None]:
    """Return (parts, order, few_shot_consistent_declared, error); error is None on success."""
    if len(text.encode("utf-8", "replace")) > MAX_BYTES:
        return None, [], None, f"Input exceeds {MAX_BYTES} bytes."
    try:
        if fmt in ("json", "yaml"):
            body, _ = _unfence(text)
            data = json.loads(body) if fmt == "json" else _yaml_load(body)
            if not isinstance(data, dict):
                return None, [], None, f"{fmt.upper()} top level must be a mapping."
            data = _lower_keys(data)
            if data is None:
                return None, [], None, "Duplicate keys that differ only by case."
        elif fmt in ("md_frontmatter", "markdown"):
            body = text
            if fmt == "md_frontmatter":
                fm, body = _split_frontmatter(text)
                if fm is None:
                    return None, [], None, "Frontmatter is not closed with '---'."
                if not isinstance(_yaml_load(fm), dict):
                    return None, [], None, "Frontmatter must be a YAML mapping."
            data, err = _markdown_to_data(body)
            if err:
                return None, [], None, err
        else:
            return None, [], None, f"Unsupported persistent format '{fmt}'."
    except (ValueError, yaml.YAMLError) as exc:
        return None, [], None, f"{fmt} parse error: {exc}"
    order = [k for k in data if k in SECTIONS]
    parts, integ, err = _validate(data)
    return parts, order, integ, err
