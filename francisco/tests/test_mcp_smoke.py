import importlib.util
import json
import sys
from pathlib import Path

import yaml
from mcp import ClientSession, StdioServerParameters, stdio_client

ROOT = Path(__file__).resolve().parents[2]


async def test_server_over_stdio():
    params = StdioServerParameters(command=sys.executable, args=["-m", "francisco.server"], cwd=str(ROOT))
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            names = {t.name for t in (await session.list_tools()).tools}
            for n in ("sumar", "validez_proposicional", "consistencia", "verificar_reglas", "tabla_verdad",
                      "equivalencia", "silogismo", "buscar_skills_dinamicas", "indexar_skills_dinamicas"):
                assert n in names
            r = await session.call_tool("validez_proposicional", {"premisas": ["p -> q", "q"], "conclusion": "p"})
            assert not r.is_error
            data = json.loads(r.content[0].text)
            assert data["valido"] is False and data["nombre_forma"] == "afirmacion_del_consecuente"
            rv = await session.call_tool(
                "verificar_reglas",
                {
                    "reglas": [
                        {"condicion": "email", "efecto": "friendly", "texto": "Friendly"},
                        {"condicion": "amber", "efecto": "~friendly", "texto": "AMBER"},
                    ],
                    "supuestos": [],
                },
            )
            assert not rv.is_error
            vdata = json.loads(rv.content[0].text)
            assert vdata["consistente"] is False and vdata["consistente_base"] is True
            assert vdata["conflictos_solapamiento"][0]["reglas"] == [0, 1]
            r = await session.call_tool("validez_proposicional", {"premisas": ["P ->"], "conclusion": "p"})
            assert r.is_error
            r = await session.call_tool("dividir", {"a": 1, "b": 0})
            assert r.is_error


def test_verificar_reglas_registered_in_server_module():
    from francisco import server

    names = {fn.__name__ for fn, _ in server.LOGIC_TOOLS}
    assert "verificar_reglas" in names


async def test_iff_chains_over_stdio_finish_within_time_limit():
    atoms = "abcdefghijklmnopqrst"
    params = StdioServerParameters(command=sys.executable, args=["-m", "francisco.server"], cwd=str(ROOT))
    async with (
        stdio_client(params) as (read, write),
        ClientSession(read, write) as session,
    ):
        await session.initialize()
        r = await session.call_tool(
            "consistencia", {"formulas": [" <-> ".join(atoms[:12])]}, read_timeout_seconds=10
        )
        assert not r.is_error
        data = json.loads(r.content[0].text)
        assert data["consistente"] is True and len(data["modelo"]) == 12
        assert list(data["modelo"].values()).count(False) % 2 == 0
        r = await session.call_tool(
            "verificar_reglas",
            {"reglas": [{"condicion": "a", "efecto": " <-> ".join(atoms), "texto": "Cadena"}]},
            read_timeout_seconds=10,
        )
        assert not r.is_error
        data = json.loads(r.content[0].text)
        assert data["consistente"] is True and len(data["modelo"]) == 20


async def test_server_name_matches_guard_and_pce_agent():
    spec = importlib.util.spec_from_file_location("pce_guard", ROOT / ".claude" / "hooks" / "pce_guard.py")
    guard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(guard)
    params = StdioServerParameters(command=sys.executable, args=["-m", "francisco.server"], cwd=str(ROOT))
    async with (
        stdio_client(params) as (read, write),
        ClientSession(read, write) as session,
    ):
        name = (await session.initialize()).server_info.name
        served = {t.name for t in (await session.list_tools()).tools}
    assert name == "Francisco-el-matematico"
    qualified = sorted(f"mcp__{name}__{t}" for t in served)
    assert all(guard._is_francisco_tool(t) for t in qualified)
    agent = (ROOT / ".claude" / "agents" / "pce.md").read_text(encoding="utf-8")
    tools = [t.strip() for t in yaml.safe_load(agent.split("---")[1])["tools"].split(",")]
    assert sorted(t for t in tools if t.startswith("mcp__")) == qualified
    for bad in (
        "mcp__francisco__consistencia",
        "mcp__otro__consistencia",
        f"mcp__{name}__inexistente",
        f"mcp__{name}-evil__consistencia",
        f"mcp__evil-{name}__consistencia",
    ):
        assert not guard._is_francisco_tool(bad), bad
