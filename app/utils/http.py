
"""Chamadas HTTP com tempo limite e cabeçalhos padrão."""

import requests

from app.config.settings import settings


def get_json(url: str, params: dict | None = None):
    # User-Agent identifica quem está chamando.
    headers = {"User-Agent": "FinBot-FATEC/1.0"}

    # Token da brapi, quando configurado.
    token = (
        settings.brapi_token.get_secret_value()
        if settings.brapi_token
        else ""
    )

    if token and "brapi.dev" in url:
        headers["Authorization"] = f"Bearer {token}"

    # Desiste após 15 segundos se a API não responder.
    resposta = requests.get(
        url,
        params=params,
        headers=headers,
        timeout=15,
    )
    resposta.raise_for_status()

    return resposta.json()
