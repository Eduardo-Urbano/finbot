"""Ferramenta para consultar a base de conhecimento educacional do FinBot."""
from langchain_core.tools import tool

from app.rag.busca import buscar


@tool
def buscar_documentos(consulta: str) -> list[dict]:
    """Busca trechos sobre CDI, renda fixa, Tesouro Direto, FIIs, ações, B3 e impostos.

    consulta: termos em português, por exemplo: tabela regressiva imposto CDB.
    Retorna até três trechos e seus arquivos de origem.
    """
    resultados = buscar(consulta, k=3)
    return resultados or [{"aviso": "Nenhum trecho relevante encontrado nos documentos."}]
