"""Indice de skills dinamicas: chunks Markdown -> embeddings (Ollama /api/embed) -> SQLite -> coseno (numpy).

Nunca lanza excepciones hacia el servidor por fallos del modelo de embeddings: devuelve un dict con "error".
Solo contacta a OLLAMA_HOST.
"""
from __future__ import annotations

import os
import re
import sqlite3
from pathlib import Path
from typing import Any

import httpx
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
CHUNK_CHARS = 800
CHUNK_OVERLAP = 100
BATCH = 16
MAX_K = 5
MAX_QUERY = 2000


def _skills_dir() -> Path:
    return Path(os.environ.get("PCE_DYNAMIC_SKILLS_DIR", ROOT / "skills" / "dinamicas"))


def _db_path() -> Path:
    return Path(os.environ.get("PCE_SKILLS_DB", ROOT / "data" / "skills_index.sqlite"))


def _host() -> str:
    return os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")


def _model() -> str:
    return os.environ.get("PCE_EMBED_MODEL", "qwen3-embedding:0.6b")


class EmbedError(RuntimeError):
    pass


def _embed(texts: list[str]) -> list[list[float]]:
    """Embeddings via POST {OLLAMA_HOST}/api/embed."""
    try:
        r = httpx.post(
            f"{_host()}/api/embed",
            json={"model": _model(), "input": texts, "options": {"num_gpu": 0}},
            timeout=120.0,
        )
    except httpx.HTTPError as exc:
        raise EmbedError(f"No se pudo contactar a Ollama en {_host()}: {exc.__class__.__name__}") from None
    if r.status_code == 404:
        raise EmbedError(f"El modelo de embeddings '{_model()}' no esta instalado (ollama pull {_model()}).")
    if r.status_code != 200:
        raise EmbedError(f"Ollama /api/embed devolvio HTTP {r.status_code}.")
    try:
        data = r.json()
    except ValueError as exc:
        raise EmbedError(f"Respuesta JSON invalida de Ollama /api/embed: {exc}") from None
    if not isinstance(data, dict):
        raise EmbedError("Respuesta de embeddings inesperada.")
    embs = data.get("embeddings")
    if not isinstance(embs, list) or len(embs) != len(texts):
        raise EmbedError("Respuesta de embeddings inesperada.")
    return embs


# ---------------------------------------------------------------------------
# Chunking
# ---------------------------------------------------------------------------
def _split_frontmatter(raw: str) -> tuple[dict, str]:
    raw = raw.lstrip("\ufeff")
    if raw.startswith("---"):
        m = re.match(r"---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)(.*)", raw, re.S)
        if m:
            try:
                meta = yaml.safe_load(m.group(1)) or {}
            except yaml.YAMLError:
                meta = {}
            return (meta if isinstance(meta, dict) else {}), m.group(2)
    return {}, raw


def chunk_markdown(body: str, size: int = CHUNK_CHARS, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Divide por secciones Markdown; las secciones largas se parten con solapamiento."""
    sections = [s.strip() for s in re.split(r"(?m)^(?=#{1,6}\s)", body) if s.strip()]
    chunks: list[str] = []
    for sec in sections:
        if len(sec) <= size:
            chunks.append(sec)
            continue
        start = 0
        while start < len(sec):
            end = min(start + size, len(sec))
            chunks.append(sec[start:end].strip())
            if end == len(sec):
                break
            start = end - overlap
    return [c for c in chunks if c]


# ---------------------------------------------------------------------------
# Almacen
# ---------------------------------------------------------------------------
def _connect() -> sqlite3.Connection:
    p = _db_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(p)
    con.execute(
        "CREATE TABLE IF NOT EXISTS chunks ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, tema TEXT NOT NULL, skill TEXT NOT NULL, "
        "ordinal INTEGER NOT NULL, texto TEXT NOT NULL, dim INTEGER NOT NULL, emb BLOB NOT NULL, model TEXT NOT NULL)"
    )
    con.execute("CREATE TABLE IF NOT EXISTS files (tema TEXT NOT NULL, path TEXT NOT NULL, sig TEXT NOT NULL, "
                "PRIMARY KEY (tema, path))")
    return con


def listar_temas() -> list[str]:
    base = _skills_dir()
    if not base.is_dir():
        return []
    return sorted(d.name for d in base.iterdir() if d.is_dir() and not d.name.startswith(("_", ".")))


def _files_of(tema: str) -> list[Path]:
    tema_dir = _skills_dir() / tema
    if not tema_dir.is_dir():
        return []
    found: dict[str, Path] = {}
    for entry in tema_dir.iterdir():
        if entry.is_file() and entry.suffix.lower() == ".md":
            found[entry.relative_to(tema_dir).as_posix()] = entry
        elif entry.is_dir() and not entry.name.startswith(("_", ".")):
            for child in entry.iterdir():
                if child.is_file() and child.name.lower() == "skill.md":
                    found[child.relative_to(tema_dir).as_posix()] = child
    return [found[k] for k in sorted(found)]


def _sig(tema: str, files: list[Path]) -> dict[str, str]:
    base = _skills_dir() / tema
    return {
        f.relative_to(base).as_posix(): f"{f.stat().st_size}:{f.stat().st_mtime_ns}:{_model()}"
        for f in files
    }


def _resolver_tema(tema: str | None) -> str | None:
    if not tema:
        return None
    wanted = tema.strip().casefold()
    for t in listar_temas():
        if t.casefold() == wanted:
            return t
    return None


def _index_tema(con: sqlite3.Connection, tema: str) -> int:
    files = _files_of(tema)
    rows: list[tuple[str, int, str]] = []
    for f in files:
        meta, body = _split_frontmatter(f.read_text(encoding="utf-8", errors="replace"))
        skill = str(meta.get("name") or (f.parent.name if f.name.lower() == "skill.md" else f.stem))
        for i, c in enumerate(chunk_markdown(body)):
            rows.append((skill, i, c))
    embs: list[list[float]] = []
    for i in range(0, len(rows), BATCH):
        embs.extend(_embed([r[2] for r in rows[i:i + BATCH]]))
    with con:
        con.execute("DELETE FROM chunks WHERE tema = ?", (tema,))
        con.execute("DELETE FROM files WHERE tema = ?", (tema,))
        for (skill, ordinal, texto), emb in zip(rows, embs):
            arr = np.asarray(emb, dtype=np.float32)
            con.execute(
                "INSERT INTO chunks (tema, skill, ordinal, texto, dim, emb, model) VALUES (?,?,?,?,?,?,?)",
                (tema, skill, ordinal, texto, int(arr.shape[0]), arr.tobytes(), _model()),
            )
        for rel_path, sig in _sig(tema, files).items():
            con.execute("INSERT INTO files (tema, path, sig) VALUES (?,?,?)", (tema, rel_path, sig))
    return len(rows)


def _is_fresh(con: sqlite3.Connection, tema: str) -> bool:
    stored = dict(con.execute("SELECT path, sig FROM files WHERE tema = ?", (tema,)).fetchall())
    return stored == _sig(tema, _files_of(tema))


def _prune_stale_temas(con: sqlite3.Connection, active_temas: list[str]) -> None:
    """Elimina filas de chunks/files cuyos temas ya no existen en disco."""
    with con:
        if not active_temas:
            con.execute("DELETE FROM chunks")
            con.execute("DELETE FROM files")
            return
        qmarks = ",".join("?" for _ in active_temas)
        params = tuple(active_temas)
        con.execute(f"DELETE FROM chunks WHERE tema NOT IN ({qmarks})", params)  # noqa: S608
        con.execute(f"DELETE FROM files WHERE tema NOT IN ({qmarks})", params)  # noqa: S608


def indexar_skills_dinamicas(tema: str | None = None) -> dict:
    try:
        temas = listar_temas()
        if tema:
            resuelto = _resolver_tema(tema)
            if resuelto is None:
                return {"indexados": 0, "temas": [], "error": f"Tema desconocido: {tema[:60]!r}. Disponibles: {temas}"}
            temas = [resuelto]
        con = _connect()
        try:
            total = 0
            for t in temas:
                total += _index_tema(con, t)
            if not tema:
                _prune_stale_temas(con, temas)
        finally:
            con.close()
        return {"indexados": total, "temas": temas}
    except EmbedError as exc:
        return {"indexados": 0, "temas": [], "error": str(exc)}
    except (sqlite3.Error, OSError) as exc:
        return {"indexados": 0, "temas": [], "error": f"Error de indice: {exc.__class__.__name__}: {exc}"}


def buscar_skills_dinamicas(consulta: str, tema: str | None = None, k: int = 5) -> dict:
    if not isinstance(consulta, str) or not consulta.strip():
        return {"resultados": [], "error": "La consulta esta vacia."}
    consulta = consulta[:MAX_QUERY]
    k = max(1, min(int(k) if isinstance(k, int) and not isinstance(k, bool) else MAX_K, MAX_K))
    try:
        temas = listar_temas()
        resuelto = _resolver_tema(tema)  # un tema desconocido no filtra: se busca en todos
        objetivo = [resuelto] if resuelto else temas
        if not objetivo:
            return {"resultados": []}
        con = _connect()
        try:
            for t in objetivo:
                if not _is_fresh(con, t):
                    _index_tema(con, t)
            qmarks = ",".join("?" for _ in objetivo)
            rows = con.execute(
                f"SELECT tema, skill, texto, dim, emb FROM chunks WHERE tema IN ({qmarks}) AND model = ?",  # noqa: S608
                (*objetivo, _model()),
            ).fetchall()
        finally:
            con.close()
        if not rows:
            return {"resultados": []}
        q = np.asarray(_embed([consulta])[0], dtype=np.float32)
        qn = float(np.linalg.norm(q)) or 1.0
        scored: list[tuple[float, tuple[Any, ...]]] = []
        for row in rows:
            v = np.frombuffer(row[4], dtype=np.float32)
            if v.shape != q.shape:
                continue
            denom = (float(np.linalg.norm(v)) or 1.0) * qn
            scored.append((float(np.dot(q, v)) / denom, row))
        scored.sort(key=lambda s: s[0], reverse=True)
        return {"resultados": [
            {"skill": r[1], "tema": r[0], "fragmento": r[2], "score": round(s, 4)} for s, r in scored[:k]
        ]}
    except EmbedError as exc:
        return {"resultados": [], "error": str(exc)}
    except (sqlite3.Error, OSError) as exc:
        return {"resultados": [], "error": f"Error de indice: {exc.__class__.__name__}: {exc}"}
