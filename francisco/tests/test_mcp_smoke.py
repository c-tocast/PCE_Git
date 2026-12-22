import json
import sys
from pathlib import Path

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
