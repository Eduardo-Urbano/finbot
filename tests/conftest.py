import mongomock
import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage
from langgraph.checkpoint.memory import MemorySaver

from app.main import app
from app.agents import chatbot, grafo as grafo_modulo
from app.repository import mongo


class ModeloFalso:
    def __init__(self):
        self.vistas = []
        self.ferramentas = []
        self.ferramenta = None
        self.chamadas = []
        self._tool_chamada = False

    def bind_tools(self, ferramentas):
        self.ferramentas = ferramentas
        self._ferramentas = ferramentas
        return self

    def invoke(self, mensagens, config=None):
        self.vistas = list(mensagens)

        lembrete = any(
            "use SOMENTE estas ferramentas" in str(m.content)
            for m in mensagens
            if hasattr(m, "content")
        )

        nome = self.ferramenta or (
            "indicadores_economicos" if lembrete else None
        )

        ferramenta_usada = any(
            m.type == "tool" for m in mensagens
        )

        if nome and not ferramenta_usada:
            self.chamadas.append(f"tool:{nome}")

            argumentos = {
                "cotacao_acao": {"ticker": "PETR4"},
                "indicadores_fii": {"ticker": "MXRF11"},
                "indicadores_economicos": {},
                "tesouro_direto": {
                    "simbolo": "tesouro-selic-01032031"
                },
            }

            return AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": nome,
                        "args": argumentos[nome],
                        "id": "chamada-teste-1",
                    }
                ],
            )

        self.chamadas.append("resposta")
        return AIMessage(
            content="resposta de teste com cotação 38.45"
        )

@pytest.fixture
def falso(monkeypatch):
    from app.tools import mercado

    modelo = ModeloFalso()

    monkeypatch.setattr(
        chatbot.fabrica,
        "criar_modelo",
        lambda *args, **kwargs: modelo,
    )

    def api_falsa(url, params=None):
        if "bcdata.sgs." in url:
            codigo = url.split("sgs.")[-1].split("/")[0]
            valores = {
                "432": "13.75",
                "4389": "14.9",
                "13522": "4.5",
            }
            return [{"data": "28/11/2026", "valor": valores[codigo]}]

        if "/stocks/quote" in url:
            return {
                "results": [{
                    "data": {
                        "longName": "Petrobras",
                        "regularMarketPrice": 38.45,
                        "regularMarketChangePercent": 1.2,
                        "regularMarketTime": "2026-11-28",
                    }
                }]
            }

        if "/fii/indicators" in url:
            return {
                "fiis": [{
                    "price": 9.0,
                    "priceToNav": 0.98,
                    "dividendYield12m": 0.124,
                    "segmentType": "papel",
                    "asOfDate": "2026-11-28",
                }]
            }

        if "/treasury/indicators" in url:
            return {"results": []}

        raise ValueError(f"URL não simulada: {url}")

    monkeypatch.setattr(mercado, "get_json", api_falsa)

    return modelo


@pytest.fixture
def banco_teste(monkeypatch):
    cliente = mongomock.MongoClient()
    banco = cliente["finbot_test"]

    monkeypatch.setattr(
        mongo,
        "banco",
        lambda: banco,
    )

    yield banco

    cliente.close()


@pytest.fixture
def api(falso, banco_teste, monkeypatch):
    memoria = MemorySaver()
    grafo_teste = grafo_modulo.montar_grafo(memoria=memoria)

    monkeypatch.setattr(
        grafo_modulo,
        "grafo",
        lambda: grafo_teste,
    )

    with TestClient(app) as cliente:
        yield cliente
