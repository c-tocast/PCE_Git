"""Claude Code PreToolUse guard for the PCE agent (Prompt Checker Engineer) in this project."""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

# Project root = <root>/.claude/hooks/pce_guard.py -> parents[2]
PCE_VS_ROOT = Path(__file__).resolve().parents[2]
PCE_SKILLS_ROOT = (PCE_VS_ROOT / ".claude" / "skills" / "pce-logica").resolve()
PCE_REPO_ROOT = Path(os.environ.get("PCE_ROOT", Path(__file__).resolve().parents[2])).resolve()
ALLOWED_WRITE_FILES = frozenset({
    (PCE_VS_ROOT / "QUESTIONS.md").resolve(),
    (PCE_VS_ROOT / "FINALS.md").resolve(),
})

FRANCISCO_EXACT_TOOLS = frozenset({
    "validez_proposicional",
    "consistencia",
    "verificar_reglas",
    "tabla_verdad",
    "equivalencia",
    "silogismo",
    "buscar_skills_dinamicas",
    "indexar_skills_dinamicas",
    # calc_core tools
    "sumar",
    "restar",
    "multiplicar",
    "dividir",
    "potencia",
    "raiz_cuadrada",
    "log10",
    "evaluar_expresion",
    "roi",
    "margen",
    "markup",
    "punto_equilibrio_unidades",
    "cambio_porcentual",
    "interes_compuesto",
    "cagr",
    "valor_presente",
    "valor_futuro",
    "van",
    "tir",
    "cac",
    "ltv",
    "cpm",
    "rpm",
    "tasa_engagement",
    "tasa_conversion",
    "regalias_ebook_kdp",
    "regalias_tapa_blanda_kdp",
    "convertir_moneda",
    "regla_reinversion",
})

FORBIDDEN_TOOLS = frozenset({
    "bash",
    "powershell",
    "pwsh",
    "terminal",
    "run_in_terminal",
    "execute",
    "run_command",
    "fetch",
    "web",
    "webfetch",
    "websearch",
    "web_search",
    "web_fetch",
    "fetch_webpage",
    "runsubagent",
    "agent",
    "invoke_subagent",
    "task",
})

DISCOVERY_META_TOOLS = frozenset({
    "tool_search_tool",
    "tool_search_tool_regex",
    "tool_search_tool_bm25",
    "tool_search",
    "toolsearch",
    "search_tools",
    "list_tools",
    "vscode_list_tools",
    "activate_tools",
    "ask_questions",
    "vscode_askquestions",
    "askuserquestion",
})

READ_SEARCH_TOOLS = frozenset({
    "read",
    "read_file",
    "view",
    "get_file",
    "list_dir",
    "search",
    "grep",
    "glob",
    "find_files",
    "semantic_search",
    "text_search",
    "grep_search",
    "file_search",
    "find_by_name",
    "copilot_readfile",
    "copilot_listdirectory",
    "copilot_findfiles",
    "copilot_findtextinfiles",
    "copilot_getfile",
})

WRITE_EDIT_TOOLS = frozenset({
    "edit",
    "write",
    "create_file",
    "replace_string_in_file",
    "multi_replace_string_in_file",
    "insert_edit_into_file",
    "edit_file",
    "write_file",
    "apply_patch",
    "copilot_applypatch",
    "copilot_createfile",
    "copilot_replace_string_in_file",
    "copilot_multi_replace_string_in_file",
    "copilot_insert_edit_into_file",
})

_SINGLE_PATH_KEYS = (
    "filePath",
    "file_path",
    "path",
    "file",
    "target_file",
    "TargetFile",
    "uri",
    "directory",
    "dir",
    "folder",
    "target",
    "filename",
    "Path",
)
_LIST_PATH_KEYS = ("files", "paths", "edits", "replacements", "targets", "Edits")
_FULL_WRITE_KEYS = ("content", "text")
_OLD_TEXT_KEYS = ("oldString", "old_str", "oldText", "Target", "old_string")
_NEW_TEXT_KEYS = ("newString", "new_str", "newText", "Replacement", "replacement", "new_string", "code")
_PATCH_INPUT_KEYS = ("patch", "input", "diff")
_FRANCISCO_TOOL_RE = re.compile(r"^(?:mcp[-_/:.]+)?francisco-el-matematico[-_/:.]+([a-z0-9_]+)$")

_PROMPT_OPEN_RE = re.compile(r"<prompt(?:\s[^>]*)?>", re.IGNORECASE)
_XML_DOC_START_RE = re.compile(r"\s*(?:```xml[ \t]*\r?\n\s*)?<prompt\b", re.IGNORECASE)
_PROMPT_CLOSE_RE = re.compile(r"</prompt\s*>", re.IGNORECASE)
_FORBIDDEN_TRANSIENT_TAG_RE = re.compile(r"</?(?:prompt|system)\b[^>]*>", re.IGNORECASE)
_UNSAFE_XML_DECL_RE = re.compile(r"<!(?:DOCTYPE|ENTITY)\b", re.IGNORECASE)
_PATCH_FILE_RE = re.compile(
    r"^(?:\*\*\*\s+(?:(?:Update|Add|Delete)\s+File|(?:Move|Rename)\s+to):\s*(.+)|[+-]{3}\s+(?:[ab]/)?(.+))$",
    re.MULTILINE,
)
_RAW_PATCH_START_RE = re.compile(
    r"^(?:\*\*\*\s+(?:Begin\s+Patch|(?:Update|Add|Delete)\s+File:)|---\s+)",
    re.MULTILINE,
)
_V4A_SECTION_RE = re.compile(r"^\*\*\*\s+(Add|Update|Delete)\s+File:\s*(.+)$")


def _allow() -> dict[str, Any]:
    return {}


def _deny(reason: str) -> dict[str, Any]:
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }


def _extract_tool_name(payload: dict[str, Any]) -> str:
    raw = payload.get("tool_name") or payload.get("toolName")
    if not raw and isinstance(payload.get("toolCall"), dict):
        raw = payload["toolCall"].get("name")
    return raw.strip() if isinstance(raw, str) else ""


def _extract_tool_input(payload: dict[str, Any], *, tool_name: str = "") -> tuple[dict[str, Any] | None, str | None]:
    for key in ("tool_input", "toolInput", "toolArgs"):
        if key in payload:
            val = payload[key]
            break
    else:
        tool_call = payload.get("toolCall")
        val = tool_call.get("args") if isinstance(tool_call, dict) and "args" in tool_call else {}

    if val is None:
        return {}, None
    if isinstance(val, str):
        stripped = val.strip()
        if not stripped:
            return {}, None
        try:
            parsed = json.loads(stripped)
        except json.JSONDecodeError as exc:
            tool_tail = tool_name.lower().split("/")[-1]
            if tool_tail in ("apply_patch", "copilot_applypatch") or _RAW_PATCH_START_RE.search(stripped):
                return {"patch": val}, None
            return None, f"Malformed toolArgs JSON: {exc}"
        if not isinstance(parsed, dict):
            return None, "Normalized toolArgs must be a JSON object."
        return parsed, None
    if not isinstance(val, dict):
        return None, "tool_input must be a JSON object."
    return val, None


def _extract_cwd(payload: dict[str, Any]) -> Path | None:
    for key in ("cwd", "workspaceRoot", "workspace_root", "workspace"):
        val = payload.get(key)
        if isinstance(val, str) and val.strip():
            try:
                return _resolve_path_str(val.strip(), base_dir=None)
            except ValueError:
                return None
    return None


def _resolve_path_str(raw: str, base_dir: Path | None) -> Path:
    if "\x00" in raw:
        raise ValueError("NUL byte in path.")
    text = raw.strip()
    if not text:
        raise ValueError("Empty path.")
    if text.lower().startswith("file://"):
        parsed = urlparse(text)
        if parsed.scheme.lower() != "file":
            raise ValueError(f"Unsupported URI scheme: {parsed.scheme}")
        uri_path = unquote(parsed.path)
        if re.match(r"^/[A-Za-z]:", uri_path):
            uri_path = uri_path[1:]
        if parsed.netloc:
            text = f"//{parsed.netloc}{uri_path}"
        else:
            text = uri_path
    p = Path(text)
    if not p.is_absolute():
        if base_dir is None:
            raise ValueError(f"Relative path without base directory: {raw}")
        p = base_dir / p
    return p.resolve()


def _extract_paths(data: dict[str, Any], *, include_patch: bool = False) -> list[str]:
    paths: list[str] = []
    for key in _SINGLE_PATH_KEYS:
        val = data.get(key)
        if isinstance(val, str) and val.strip():
            paths.append(val.strip())
    for key in _LIST_PATH_KEYS:
        val = data.get(key)
        if isinstance(val, list):
            for item in val:
                if isinstance(item, str) and item.strip():
                    paths.append(item.strip())
                elif isinstance(item, dict):
                    paths.extend(_extract_paths(item, include_patch=False))
    if include_patch:
        for key in ("patch", "input", "diff"):
            val = data.get(key)
            if isinstance(val, str) and val.strip():
                for m in _PATCH_FILE_RE.finditer(val):
                    candidate = (m.group(1) or m.group(2) or "").strip()
                    if candidate and candidate != "/dev/null":
                        paths.append(candidate)
    return paths


def _is_env_path(raw: str, resolved: Path) -> bool:
    raw_norm = raw.strip().replace("\\", "/").lower()
    if raw_norm == ".env" or raw_norm.endswith("/.env"):
        return True
    return any(part.lower() == ".env" for part in resolved.parts)


def _is_francisco_tool(tool_name: str) -> bool:
    low = tool_name.lower()
    return low in FRANCISCO_EXACT_TOOLS or (
        (m := _FRANCISCO_TOOL_RE.match(low)) is not None and m.group(1) in FRANCISCO_EXACT_TOOLS
    )


def _is_active_for_pce_vs(cwd_path: Path | None, tool_input: dict[str, Any]) -> bool:
    if cwd_path is not None and cwd_path.is_relative_to(PCE_VS_ROOT):
        return True
    for raw in _extract_paths(tool_input, include_patch=True):
        try:
            resolved = _resolve_path_str(raw, base_dir=cwd_path)
        except ValueError:
            continue
        if resolved.is_relative_to(PCE_VS_ROOT):
            return True
    return False


def _audit_structured_finals(candidate_text: str) -> tuple[bool, str | None]:
    """Audit non-XML persistent prompts (yaml/json/markdown +/- frontmatter): (is_structured, error or None)."""
    err = _audit_structured_inner(candidate_text)
    return err != "transient", None if err == "transient" else err


def _audit_structured_inner(candidate_text: str) -> str | None:
    hooks_dir = str(Path(__file__).resolve().parent)
    for p in (hooks_dir, str(PCE_REPO_ROOT)):
        if p not in sys.path:
            sys.path.insert(0, p)
    try:
        import pce_formats
        from pce.compose.audit import audit_persistent_parts
    except Exception as exc:  # fail-closed if parser/auditor cannot be imported
        return f"FINALS.md audit unavailable (fail-closed): {exc}"
    try:
        fmt = pce_formats.detect_format(candidate_text)
        if fmt == "transient":
            return "transient"
        parts, order, declared, err = pce_formats.parse_persistent(candidate_text, fmt)
        if err is not None or parts is None:
            return f"FINALS.md persistent {fmt} rejected: {err}"
        idx = order.index("constraints")
        if any(s in order and order.index(s) < idx for s in ("context", "examples", "task")):
            return f"FINALS.md persistent {fmt} failed audit: constraints must precede context, examples and task."
        report = audit_persistent_parts(parts)
    except Exception as exc:  # fail-closed on unexpected parser/auditor errors
        return f"Error interno del guard ({type(exc).__name__}): fallo al auditar FINALS.md ({exc})."
    if not report.ok:
        details = "; ".join(f"[{iss.code}] ({iss.section}): {iss.detail}" for iss in report.issues)
        return f"FINALS.md persistent {fmt} failed deterministic audit: {details}"
    if declared and not report.few_shot_consistent:
        return f"FINALS.md persistent {fmt} failed audit: few_shot_consistent is false."
    return None


def _audit_finals_text(candidate_text: str, *, is_full_write: bool) -> str | None:
    is_xml_doc = bool(_XML_DOC_START_RE.match(candidate_text))
    if not is_xml_doc and _PROMPT_OPEN_RE.search(candidate_text):
        return "FINALS.md non-XML document must not embed a <prompt> tag (audit bypass); use a pure XML document."
    if not is_xml_doc and candidate_text.strip():
        structured, err = _audit_structured_finals(candidate_text)
        if structured:
            return err
    if is_xml_doc:
        if _UNSAFE_XML_DECL_RE.search(candidate_text):
            return "FINALS.md XML rejected: DOCTYPE and ENTITY declarations are forbidden."
        open_match = _PROMPT_OPEN_RE.search(candidate_text)
        assert open_match is not None
        tail = candidate_text[open_match.start():]
        close_match = _PROMPT_CLOSE_RE.search(tail)
        if close_match is None:
            return "FINALS.md XML must contain a single <prompt> document with no trailing content (missing </prompt>)."
        fenced = candidate_text.lstrip().lower().startswith("```")
        rest = tail[close_match.end():]
        if not re.fullmatch(r"\s*(?:```\s*)?" if fenced else r"\s*", rest):
            return "FINALS.md XML must contain a single <prompt> document with no trailing content."
        xml_text = tail[:close_match.end()]

        repo_str = str(PCE_REPO_ROOT)
        if repo_str not in sys.path:
            sys.path.insert(0, repo_str)
        try:
            from pce.compose.audit import audit_persistent_xml
        except Exception as exc:  # fail-closed if auditor cannot be imported
            return f"FINALS.md audit unavailable (fail-closed): {exc}"

        try:
            report = audit_persistent_xml(xml_text)
        except Exception as exc:  # fail-closed on unexpected auditor errors
            return f"Error interno del guard ({type(exc).__name__}): fallo al auditar XML de FINALS.md ({exc})."
        if not report.ok:
            details = "; ".join(f"[{iss.code}] ({iss.section}): {iss.detail}" for iss in report.issues)
            return f"FINALS.md persistent XML failed deterministic audit: {details}"
        if not report.few_shot_consistent or (
            "few_shot_consistent: true" in xml_text.lower() and not report.few_shot_consistent
        ):
            return "FINALS.md persistent XML failed audit: few_shot_consistent is false."
        return None

    if is_full_write and candidate_text.strip():
        word_count = len(candidate_text.split())
        if word_count > 200:
            return f"FINALS.md transient prompt exceeds 200-word ceiling ({word_count} words)."
        if _FORBIDDEN_TRANSIENT_TAG_RE.search(candidate_text):
            return "FINALS.md transient prompt must not contain <prompt> or <system> XML tags."
    return None


def _extract_first_str(mapping: dict[str, Any], keys: tuple[str, ...]) -> str | None:
    for key in keys:
        val = mapping.get(key)
        if isinstance(val, str):
            return val
    return None


def _read_existing_finals(finals_path: Path) -> tuple[str | None, str | None]:
    if not finals_path.is_file():
        return None, "FINALS.md partial edit denied (fail-closed): target file does not exist on disk to reconstruct."
    try:
        return finals_path.read_text(encoding="utf-8", errors="replace"), None
    except OSError as exc:
        return None, f"FINALS.md partial edit denied (fail-closed): failed to read existing file ({exc})."


def _apply_partial_replacement(
    current: str, old_text: str | None, new_text: str | None, replace_all: bool = False
) -> tuple[str | None, str | None]:
    if new_text is None:
        return None, "FINALS.md partial edit denied (fail-closed): requires replacement text."
    if not old_text:
        if current == "" and new_text.strip():
            return new_text, None
        return None, "FINALS.md partial edit denied (fail-closed): requires matching old text on non-empty file."
    if old_text not in current:
        return None, "FINALS.md partial edit denied (fail-closed): old text not found in current FINALS.md."
    return (current.replace(old_text, new_text) if replace_all else current.replace(old_text, new_text, 1)), None


def _reconstruct_finals_from_patch(
    patch_text: str,
    *,
    finals_path: Path,
) -> tuple[str | None, str | None]:
    lines = patch_text.splitlines()
    sections: list[tuple[str, str, list[str]]] = []
    cur_op: str | None = None
    cur_path: str | None = None
    cur_body: list[str] = []

    for line in lines:
        if line.startswith("*** Begin Patch"):
            continue
        if line.startswith("*** End Patch"):
            break
        m = _V4A_SECTION_RE.match(line)
        if m:
            if cur_op is not None and cur_path is not None:
                sections.append((cur_op, cur_path, cur_body))
            cur_op = m.group(1)
            cur_path = m.group(2).strip()
            cur_body = []
            continue
        if line.startswith("*** Move to:") or line.startswith("*** Rename to:"):
            return (
                None,
                "FINALS.md apply_patch denied (fail-closed): Move to / Rename to directives are forbidden in patches touching FINALS.md.",
            )
        if cur_op is not None:
            cur_body.append(line)

    if cur_op is not None and cur_path is not None:
        sections.append((cur_op, cur_path, cur_body))

    finals_sections: list[tuple[str, list[str]]] = []
    for op, raw_path, body in sections:
        try:
            resolved = _resolve_path_str(raw_path, base_dir=PCE_VS_ROOT)
        except ValueError:
            continue
        if resolved == finals_path:
            finals_sections.append((op, body))

    if not finals_sections:
        return (
            None,
            "FINALS.md apply_patch denied (fail-closed): no reconstructable V4A patch section targeting FINALS.md.",
        )

    current: str | None = None
    for op, body in finals_sections:
        if op == "Delete":
            return None, "FINALS.md apply_patch denied (fail-closed): deleting FINALS.md via apply_patch is forbidden."

        if op == "Add":
            if current is None and finals_path.is_file():
                current, read_err = _read_existing_finals(finals_path)
                if read_err is not None:
                    return None, f"FINALS.md apply_patch denied (fail-closed): {read_err}"
            if current:
                return None, "FINALS.md apply_patch denied (fail-closed): Add File on non-empty FINALS.md."
            added_lines: list[str] = []
            for bline in body:
                if bline == "*** End of File":
                    continue
                if not bline.startswith("+"):
                    return None, "FINALS.md apply_patch denied (fail-closed): invalid line in Add File section."
                added_lines.append(bline[1:])
            if not added_lines:
                return None, "FINALS.md apply_patch denied (fail-closed): empty Add File patch."
            current = "\n".join(added_lines)
            continue

        # op == "Update"
        if current is None:
            current, read_err = _read_existing_finals(finals_path)
            if read_err is not None or current is None:
                return None, f"FINALS.md apply_patch denied (fail-closed): {read_err or 'cannot read FINALS.md.'}"

        hunks: list[list[str]] = []
        active_hunk: list[str] | None = None
        for bline in body:
            if bline == "*** End of File":
                continue
            if bline.startswith("@@"):
                if active_hunk is not None:
                    hunks.append(active_hunk)
                active_hunk = []
                continue
            if active_hunk is None:
                return None, "FINALS.md apply_patch denied (fail-closed): Update File content outside @@ hunk."
            active_hunk.append(bline)
        if active_hunk is not None:
            hunks.append(active_hunk)

        if not hunks:
            return None, "FINALS.md apply_patch denied (fail-closed): Update File patch has no @@ hunks."

        current_lines = current.splitlines()
        search_pos = 0
        for hunk in hunks:
            orig_lines: list[str] = []
            new_lines: list[str] = []
            for hline in hunk:
                if hline.startswith(" "):
                    orig_lines.append(hline[1:])
                    new_lines.append(hline[1:])
                elif hline.startswith("-"):
                    orig_lines.append(hline[1:])
                elif hline.startswith("+"):
                    new_lines.append(hline[1:])
                else:
                    return None, "FINALS.md apply_patch denied (fail-closed): unrecognized line prefix in @@ hunk."

            if not orig_lines and not new_lines:
                return None, "FINALS.md apply_patch denied (fail-closed): empty @@ hunk."

            if not orig_lines:
                if current == "" and not current_lines:
                    current_lines = list(new_lines)
                    search_pos = len(current_lines)
                    continue
                return (
                    None,
                    "FINALS.md apply_patch denied (fail-closed): Update hunk requires context/delete lines on non-empty file.",
                )

            match_idx: int | None = None
            max_start = len(current_lines) - len(orig_lines)
            for idx in range(search_pos, max_start + 1):
                if current_lines[idx : idx + len(orig_lines)] == orig_lines:
                    match_idx = idx
                    break
            if match_idx is None:
                return (
                    None,
                    "FINALS.md apply_patch denied (fail-closed): patch hunk context/delete lines not found in current FINALS.md.",
                )
            current_lines[match_idx : match_idx + len(orig_lines)] = new_lines
            search_pos = match_idx + len(new_lines)

        current = "\n".join(current_lines)

    if current is None:
        return None, "FINALS.md apply_patch denied (fail-closed): could not reconstruct FINALS.md."
    return current, None


def _collect_finals_candidates(
    tool_input: dict[str, Any],
    *,
    finals_path: Path,
) -> tuple[list[tuple[str, bool]], str | None]:
    candidates: list[tuple[str, bool]] = []
    for key in _FULL_WRITE_KEYS:
        val = tool_input.get(key)
        if isinstance(val, str):
            candidates.append((val, True))

    top_old = _extract_first_str(tool_input, _OLD_TEXT_KEYS)
    top_new = _extract_first_str(tool_input, _NEW_TEXT_KEYS)
    if not candidates and (top_old is not None or top_new is not None):
        current, read_err = _read_existing_finals(finals_path)
        if read_err is not None or current is None:
            return [], read_err or "FINALS.md partial edit denied (fail-closed)."
        reconstructed, rep_err = _apply_partial_replacement(
            current, top_old, top_new, tool_input.get("replace_all") is True
        )
        if rep_err is not None or reconstructed is None:
            return [], rep_err or "FINALS.md partial edit denied (fail-closed)."
        candidates.append((reconstructed, True))

    simulated: str | None = None
    has_list_partial = False
    for list_key in ("edits", "replacements", "Edits"):
        items = tool_input.get(list_key)
        if not isinstance(items, list):
            continue
        for item in items:
            if not isinstance(item, dict):
                continue
            item_paths = _extract_paths(item, include_patch=False)
            targets_finals = not item_paths
            for raw_p in item_paths:
                try:
                    resolved = _resolve_path_str(raw_p, base_dir=PCE_VS_ROOT)
                    if resolved == finals_path:
                        targets_finals = True
                except ValueError:
                    targets_finals = True
            if not targets_finals:
                continue

            full_item = _extract_first_str(item, _FULL_WRITE_KEYS)
            if full_item is not None:
                candidates.append((full_item, True))
                simulated = full_item
                continue

            item_old = _extract_first_str(item, _OLD_TEXT_KEYS)
            item_new = _extract_first_str(item, _NEW_TEXT_KEYS)
            if item_old is not None or item_new is not None:
                if simulated is None:
                    simulated, read_err = _read_existing_finals(finals_path)
                    if read_err is not None or simulated is None:
                        return [], read_err or "FINALS.md partial edit denied (fail-closed)."
                simulated, rep_err = _apply_partial_replacement(
                    simulated, item_old, item_new, item.get("replace_all") is True
                )
                if rep_err is not None or simulated is None:
                    return [], rep_err or "FINALS.md partial edit denied (fail-closed)."
                has_list_partial = True

    if has_list_partial and simulated is not None:
        candidates.append((simulated, True))
    return candidates, None


def evaluate_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a PreToolUse payload and return allow ({}) or deny JSON."""
    if not isinstance(payload, dict):
        return _deny("Invalid PreToolUse payload: expected JSON object.")

    tool_name = _extract_tool_name(payload)
    if not tool_name:
        return _deny("Invalid PreToolUse payload: missing tool name.")

    cwd_path = _extract_cwd(payload)
    raw_input_obj: Any = None
    for key in ("tool_input", "toolInput", "toolArgs"):
        if key in payload:
            raw_input_obj = payload[key]
            break
    else:
        tool_call = payload.get("toolCall")
        if isinstance(tool_call, dict) and "args" in tool_call:
            raw_input_obj = tool_call["args"]

    tool_input, input_err = _extract_tool_input(payload, tool_name=tool_name)
    if cwd_path is not None and not cwd_path.is_relative_to(PCE_VS_ROOT):
        pce_vs_norm = str(PCE_VS_ROOT).replace("\\", "/").lower()
        refs_pce_vs = (
            isinstance(raw_input_obj, str)
            and pce_vs_norm in re.sub(r"[\\/]+", "/", raw_input_obj).lower()
        )
        if not refs_pce_vs and not _is_active_for_pce_vs(cwd_path, tool_input or {}):
            return _allow()

    if input_err is not None or tool_input is None:
        return _deny(input_err or "Invalid PreToolUse tool_input.")

    if not _is_active_for_pce_vs(cwd_path, tool_input):
        return _allow()

    if _is_francisco_tool(tool_name):
        return _allow()

    tool_lower = tool_name.lower()
    tool_tail = tool_lower.split("/")[-1]
    if tool_lower in FORBIDDEN_TOOLS or tool_tail in FORBIDDEN_TOOLS:
        return _deny(f"Tool '{tool_name}' is forbidden in {PCE_VS_ROOT}.")

    if tool_lower in DISCOVERY_META_TOOLS or tool_tail in DISCOVERY_META_TOOLS:
        return _allow()

    if tool_lower in READ_SEARCH_TOOLS or tool_tail in READ_SEARCH_TOOLS:
        base = cwd_path if cwd_path is not None else PCE_VS_ROOT
        for raw in _extract_paths(tool_input, include_patch=False):
            try:
                resolved = _resolve_path_str(raw, base_dir=base)
            except ValueError as exc:
                return _deny(f"Invalid read/search path '{raw}': {exc}")
            if _is_env_path(raw, resolved):
                return _deny(f"Reading .env files is forbidden: '{raw}'.")
            if not (resolved.is_relative_to(PCE_VS_ROOT) or resolved.is_relative_to(PCE_SKILLS_ROOT)):
                return _deny(
                    f"Read/search path '{resolved}' is outside the allowed project and pce-logica skills roots."
                )
        for pattern_key in ("includePattern", "filePattern", "pattern", "glob"):
            pat = tool_input.get(pattern_key)
            if isinstance(pat, str) and (".." in pat or ".env" in pat.lower()):
                return _deny(f"Unsafe search pattern in '{pattern_key}'.")
            if (
                isinstance(pat, str)
                and (pattern_key != "pattern" or tool_tail == "glob")  # Grep 'pattern' is a regex, not a path
                and re.match(r"[A-Za-z]:|[\\/]", pat)
            ):
                prefix = re.split(r"[*?\[{]", pat, maxsplit=1)[0]
                try:
                    pres = _resolve_path_str(prefix, base_dir=base)
                except ValueError:
                    return _deny(f"Unsafe absolute search pattern in '{pattern_key}'.")
                if not (pres.is_relative_to(PCE_VS_ROOT) or pres.is_relative_to(PCE_SKILLS_ROOT)):
                    return _deny(f"Absolute search pattern '{pat}' is outside the allowed roots.")
        return _allow()

    if tool_lower in WRITE_EDIT_TOOLS or tool_tail in WRITE_EDIT_TOOLS:
        has_patch_payload = any(
            isinstance(tool_input.get(k), str) and tool_input.get(k).strip()
            for k in _PATCH_INPUT_KEYS
        )
        include_patch = tool_tail in ("apply_patch", "copilot_applypatch") or has_patch_payload
        raw_paths = _extract_paths(tool_input, include_patch=include_patch)
        if not raw_paths:
            return _deny("Write/edit tool denied (fail-closed): no target file path provided.")

        finals_path = (PCE_VS_ROOT / "FINALS.md").resolve()
        targets_finals = False
        for raw in raw_paths:
            try:
                resolved = _resolve_path_str(raw, base_dir=PCE_VS_ROOT)
            except ValueError as exc:
                return _deny(f"Invalid write/edit path '{raw}': {exc}")
            if _is_env_path(raw, resolved) or resolved not in ALLOWED_WRITE_FILES:
                return _deny(
                    f"Write/edit target '{resolved}' is forbidden; only QUESTIONS.md and FINALS.md in the project root are writable."
                )
            if resolved == finals_path:
                targets_finals = True

        if targets_finals:
            is_patch_tool = tool_tail in ("apply_patch", "copilot_applypatch")
            audited_any = False
            if is_patch_tool or has_patch_payload:
                patch_str = _extract_first_str(tool_input, _PATCH_INPUT_KEYS)
                if not patch_str or not patch_str.strip():
                    return _deny("FINALS.md apply_patch denied (fail-closed): empty patch payload.")
                reconstructed, patch_err = _reconstruct_finals_from_patch(patch_str, finals_path=finals_path)
                if patch_err is not None or reconstructed is None:
                    return _deny(patch_err or "FINALS.md apply_patch denied (fail-closed).")
                err = _audit_finals_text(reconstructed, is_full_write=True)
                if err is not None:
                    return _deny(err)
                audited_any = True
                if is_patch_tool:
                    return _allow()
            candidates, collect_err = _collect_finals_candidates(tool_input, finals_path=finals_path)
            if collect_err is not None:
                return _deny(collect_err)
            if not candidates and not audited_any:
                return _deny("FINALS.md write/edit denied (fail-closed): no auditable content provided.")
            for candidate_text, is_full_write in candidates:
                err = _audit_finals_text(candidate_text, is_full_write=is_full_write)
                if err is not None:
                    return _deny(err)
        return _allow()

    return _deny(f"Unrecognized tool '{tool_name}' denied (fail-closed) in {PCE_VS_ROOT}.")


def _emit(decision: dict[str, Any]) -> None:
    data = (json.dumps(decision, ensure_ascii=True) + "\n").encode("utf-8")
    sys.stdout.buffer.write(data)
    sys.stdout.buffer.flush()


def main() -> int:
    try:
        raw_stdin = sys.stdin.buffer.read().decode("utf-8")
    except Exception as exc:
        _emit(_deny(f"Failed to read PreToolUse stdin: {exc}"))
        return 0

    if not raw_stdin or not raw_stdin.strip():
        _emit(_deny("Empty PreToolUse stdin payload."))
        return 0

    try:
        payload = json.loads(raw_stdin)
    except json.JSONDecodeError as exc:
        _emit(_deny(f"Malformed PreToolUse JSON: {exc}"))
        return 0

    try:
        decision = evaluate_payload(payload)
    except Exception as exc:
        decision = _deny(f"Error interno del guard ({type(exc).__name__}): {exc}")
    _emit(decision)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
