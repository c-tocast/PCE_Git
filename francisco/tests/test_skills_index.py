import hashlib

import numpy as np
import pytest

from francisco import skills_index as si


def fake_embed(texts):
    out = []
    for t in texts:
        v = np.zeros(16, dtype=np.float32)
        for w in t.lower().split():
            v[int(hashlib.md5(w.encode()).hexdigest(), 16) % 16] += 1
        out.append(v.tolist())
    return out


@pytest.fixture()
def env(tmp_path, monkeypatch):
    base = tmp_path / "din"
    (base / "estadistica").mkdir(parents=True)
    (base / "_oculto").mkdir()
    (base / "estadistica" / "muestreo.md").write_text(
        "---\nname: muestreo\n---\n# Muestreo\n" + "muestra sesgada encuesta poblacion " * 40 + "\n# Otro\nregresion lineal\n",
        encoding="utf-8")
    (base / "_oculto" / "x.md").write_text("# secreto\nnada", encoding="utf-8")
    monkeypatch.setenv("PCE_DYNAMIC_SKILLS_DIR", str(base))
    monkeypatch.setenv("PCE_SKILLS_DB", str(tmp_path / "db" / "i.sqlite"))
    monkeypatch.setattr(si, "_embed", fake_embed)
    return base


def test_chunking_overlap():
    chunks = si.chunk_markdown("# T\n" + "x" * 2000)
    assert len(chunks) >= 3 and all(len(c) <= 800 for c in chunks)


def test_index_and_search(env):
    r = si.indexar_skills_dinamicas()
    assert r["temas"] == ["estadistica"] and r["indexados"] >= 2
    res = si.buscar_skills_dinamicas("muestra sesgada encuesta", tema="estadistica", k=2)
    assert res["resultados"] and res["resultados"][0]["skill"] == "muestreo"
    assert res["resultados"][0]["tema"] == "estadistica"
    assert si.buscar_skills_dinamicas("x", tema="inexistente")["resultados"]  # tema desconocido: busca en todos


def test_lazy_index_and_reindex_on_change(env):
    assert si.buscar_skills_dinamicas("regresion lineal")["resultados"]
    (env / "estadistica" / "nuevo.md").write_text("# Nuevo\nbayes teorema prior", encoding="utf-8")
    res = si.buscar_skills_dinamicas("bayes teorema prior", k=1)
    assert res["resultados"][0]["skill"] == "nuevo"


def test_embedding_error_never_raises(env, monkeypatch):
    def boom(texts):
        raise si.EmbedError("modelo ausente")
    monkeypatch.setattr(si, "_embed", boom)
    assert "error" in si.buscar_skills_dinamicas("hola")
    assert "error" in si.indexar_skills_dinamicas()


def test_no_skills(tmp_path, monkeypatch):
    monkeypatch.setenv("PCE_DYNAMIC_SKILLS_DIR", str(tmp_path / "nada"))
    monkeypatch.setenv("PCE_SKILLS_DB", str(tmp_path / "i.sqlite"))
    assert si.buscar_skills_dinamicas("algo") == {"resultados": []}


def test_embed_payload_forces_num_gpu_zero(monkeypatch):
    captured = {}

    class _FakeResp:
        status_code = 200

        def json(self):
            return {"embeddings": [[0.1, 0.2]]}

    def fake_post(url, *, json=None, timeout=None):
        captured["url"] = url
        captured["json"] = json
        captured["timeout"] = timeout
        return _FakeResp()

    monkeypatch.setattr(si.httpx, "post", fake_post)
    embs = si._embed(["hola"])
    assert embs == [[0.1, 0.2]]
    assert captured["url"].endswith("/api/embed")
    assert captured["json"]["options"] == {"num_gpu": 0}


@pytest.mark.parametrize("bad_reply", ["not-json", "list-json"])
def test_invalid_ollama_json_returns_graceful_error_dict(tmp_path, monkeypatch, bad_reply):
    base = tmp_path / "din"
    (base / "tema1").mkdir(parents=True)
    (base / "tema1" / "doc.md").write_text("# Doc\ncontenido util", encoding="utf-8")
    monkeypatch.setenv("PCE_DYNAMIC_SKILLS_DIR", str(base))
    monkeypatch.setenv("PCE_SKILLS_DB", str(tmp_path / "db.sqlite"))

    class _BadResp:
        status_code = 200

        def json(self):
            if bad_reply == "not-json":
                raise ValueError("Expecting value")
            return ["not", "a", "dict"]

    monkeypatch.setattr(si.httpx, "post", lambda *a, **k: _BadResp())
    r_idx = si.indexar_skills_dinamicas()
    assert r_idx["indexados"] == 0 and r_idx["temas"] == [] and "error" in r_idx
    r_search = si.buscar_skills_dinamicas("contenido")
    assert r_search["resultados"] == [] and "error" in r_search


def test_utf8_bom_frontmatter_parsing(env):
    (env / "estadistica" / "bom.md").write_text(
        "\ufeff---\r\nname: con_bom\r\n---\r\n# Seccion\r\nvarianza desviacion estandar\r\n",
        encoding="utf-8",
    )
    r = si.indexar_skills_dinamicas()
    assert "error" not in r
    res = si.buscar_skills_dinamicas("varianza desviacion estandar", tema="estadistica", k=1)
    assert res["resultados"] and res["resultados"][0]["skill"] == "con_bom"


def test_stale_topic_pruned_on_full_reindex(env):
    import shutil
    import sqlite3

    (env / "obsoleto").mkdir()
    (env / "obsoleto" / "viejo.md").write_text("# Viejo\ncriptografia asimetrica rsa", encoding="utf-8")
    r1 = si.indexar_skills_dinamicas()
    assert set(r1["temas"]) == {"estadistica", "obsoleto"}

    shutil.rmtree(env / "obsoleto")
    r2 = si.indexar_skills_dinamicas()
    assert r2["temas"] == ["estadistica"]

    con = sqlite3.connect(si._db_path())
    try:
        chunk_temas = {row[0] for row in con.execute("SELECT DISTINCT tema FROM chunks").fetchall()}
        file_temas = {row[0] for row in con.execute("SELECT DISTINCT tema FROM files").fetchall()}
    finally:
        con.close()
    assert chunk_temas == {"estadistica"} and file_temas == {"estadistica"}


def test_nested_skill_md_indexing_fallback_skip_hidden_and_lazy_reindex(tmp_path, monkeypatch):
    import sqlite3

    base = tmp_path / "copilot_skills"
    (base / "Gus" / "python-patterns").mkdir(parents=True)
    (base / "Gus" / "security-auditor").mkdir(parents=True)
    (base / "Gus" / "_hidden").mkdir(parents=True)
    (base / "Gus" / ".dot").mkdir(parents=True)

    # Frontmatter name present -> uses frontmatter name
    (base / "Gus" / "python-patterns" / "SKILL.md").write_text(
        "---\nname: python-patterns-custom\n---\n# Python\nasyncio dataclass pathlib typing\n",
        encoding="utf-8",
    )
    # Frontmatter name absent -> falls back to parent directory name (NOT 'SKILL')
    (base / "Gus" / "security-auditor" / "SKILL.md").write_text(
        "# Security Audit\nowasp ssrf idor xss audit\n",
        encoding="utf-8",
    )
    # Hidden/dot subdirectories must be skipped
    (base / "Gus" / "_hidden" / "SKILL.md").write_text("# Hidden\nsecreto_oculto_xyz\n", encoding="utf-8")
    (base / "Gus" / ".dot" / "SKILL.md").write_text("# Dot\nsecreto_punto_xyz\n", encoding="utf-8")

    monkeypatch.setenv("PCE_DYNAMIC_SKILLS_DIR", str(base))
    monkeypatch.setenv("PCE_SKILLS_DB", str(tmp_path / "db" / "nested.sqlite"))
    monkeypatch.setattr(si, "_embed", fake_embed)

    r = si.indexar_skills_dinamicas()
    assert "error" not in r
    assert r["temas"] == ["Gus"]
    assert r["indexados"] == 2

    # Verify SQLite files table stores normalized relative paths without SKILL.md collision
    con = sqlite3.connect(si._db_path())
    try:
        stored_paths = {row[0] for row in con.execute("SELECT path FROM files WHERE tema = 'Gus'").fetchall()}
        stored_skills = {row[0] for row in con.execute("SELECT skill FROM chunks WHERE tema = 'Gus'").fetchall()}
    finally:
        con.close()
    assert stored_paths == {"python-patterns/SKILL.md", "security-auditor/SKILL.md"}
    assert stored_skills == {"python-patterns-custom", "security-auditor"}

    res_sec = si.buscar_skills_dinamicas("owasp ssrf idor xss", tema="Gus", k=2)
    assert res_sec["resultados"]
    assert res_sec["resultados"][0]["skill"] == "security-auditor"
    assert res_sec["resultados"][0]["tema"] == "Gus"

    # Lazy reindex when one nested SKILL.md changes
    (base / "Gus" / "python-patterns" / "SKILL.md").write_text(
        "---\nname: python-patterns-custom\n---\n# Python\npytest fixtures monkeypatch parametrize\n",
        encoding="utf-8",
    )
    res_lazy = si.buscar_skills_dinamicas("pytest fixtures monkeypatch parametrize", tema="Gus", k=1)
    assert res_lazy["resultados"]
    assert res_lazy["resultados"][0]["skill"] == "python-patterns-custom"
    assert "monkeypatch" in res_lazy["resultados"][0]["fragmento"]


def test_buscar_skills_dinamicas_enforces_max_k_five_without_dedup(tmp_path, monkeypatch):
    base = tmp_path / "copilot_skills"
    (base / "Gus" / "mega-skill").mkdir(parents=True)
    # Single skill with 8 distinct Markdown sections -> 8 chunks
    sections = "\n".join(
        f"# Section {i}\nalpha beta gamma token{i} " + ("detail " * 10)
        for i in range(8)
    )
    (base / "Gus" / "mega-skill" / "SKILL.md").write_text(sections, encoding="utf-8")

    monkeypatch.setenv("PCE_DYNAMIC_SKILLS_DIR", str(base))
    monkeypatch.setenv("PCE_SKILLS_DB", str(tmp_path / "db" / "maxk.sqlite"))
    monkeypatch.setattr(si, "_embed", fake_embed)

    assert si.MAX_K == 5

    # Requesting k=10 is clamped to MAX_K = 5
    res_clamped = si.buscar_skills_dinamicas("alpha beta gamma", tema="Gus", k=10)
    assert "error" not in res_clamped
    assert len(res_clamped["resultados"]) == 5
    # Chunks are NOT deduplicated by skill
    assert all(item["skill"] == "mega-skill" for item in res_clamped["resultados"])

    # Default k is 5
    res_default = si.buscar_skills_dinamicas("alpha beta gamma", tema="Gus")
    assert "error" not in res_default
    assert len(res_default["resultados"]) == 5
