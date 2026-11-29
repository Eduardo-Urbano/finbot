"""Testes da Aula 5: RAG, indexação, busca e ferramenta."""
from app.rag.busca import buscar
from app.rag.indexador import ler_documentos, quebrar_em_chunks
from app.tools.conhecimento import buscar_documentos


def test_chunks_respeitam_tamanho():
    texto = "\n\n".join(f"Parágrafo {i} " + "x" * 200 for i in range(10))
    chunks = quebrar_em_chunks(texto, tamanho=700)
    assert len(chunks) > 1
    assert all(len(chunk) <= 920 for chunk in chunks)


def test_le_documentos():
    nomes = {doc["fonte"] for doc in ler_documentos()}
    assert "tesouro_direto.md" in nomes
    assert len(nomes) >= 5


def test_busca_acha_documento_certo(documentos_indexados):
    assert buscar("tabela regressiva imposto de renda 22,5%")[0]["fonte"] == "impostos_investimentos.md"
    assert buscar("P/VP dividend yield fundo imobiliário")[0]["fonte"] == "fundos_imobiliarios.md"
    assert buscar("FGC 250 mil garantia")[0]["fonte"] == "renda_fixa_cdi.md"


def test_ferramenta_de_busca(documentos_indexados):
    trechos = buscar_documentos.invoke({"consulta": "marcação a mercado"})
    assert trechos[0]["fonte"] == "tesouro_direto.md"
