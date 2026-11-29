"""Leitura, divisão em chunks e indexação dos documentos no MongoDB."""
from pathlib import Path

from app.repository import mongo

PASTA = Path(__file__).resolve().parents[2] / "documentos"


def colecao():
    return mongo.banco()["chunks"]


def ler_documentos(pasta: Path = PASTA) -> list[dict]:
    documentos = []
    if not pasta.exists():
        return documentos
    for arquivo in sorted(pasta.glob("*")):
        if arquivo.suffix.lower() not in (".md", ".txt"):
            continue
        texto = arquivo.read_text(encoding="utf-8").strip()
        if texto:
            documentos.append({"fonte": arquivo.name, "texto": texto})
    return documentos


def dividir_paragrafo(paragrafo: str, tamanho: int) -> list[str]:
    if len(paragrafo) <= tamanho:
        return [paragrafo]
    partes, atual = [], ""
    for palavra in paragrafo.split():
        if atual and len(atual) + 1 + len(palavra) > tamanho:
            partes.append(atual)
            atual = palavra
        else:
            atual = f"{atual} {palavra}".strip()
    if atual:
        partes.append(atual)
    return partes


def quebrar_em_chunks(texto: str, tamanho: int = 700, sobreposicao: int = 1) -> list[str]:
    paragrafos = [
        parte
        for paragrafo in texto.split("\n\n")
        if paragrafo.strip()
        for parte in dividir_paragrafo(paragrafo.strip(), tamanho)
    ]
    chunks, atual = [], []
    for paragrafo in paragrafos:
        if atual and len("\n\n".join(atual + [paragrafo])) > tamanho:
            chunks.append("\n\n".join(atual))
            atual = atual[-sobreposicao:] if sobreposicao else []
        atual.append(paragrafo)
    if atual:
        chunks.append("\n\n".join(atual))
    return chunks


def indexar(pasta: Path = PASTA) -> int:
    registros = [
        {"fonte": doc["fonte"], "ordem": i, "texto": chunk}
        for doc in ler_documentos(pasta)
        for i, chunk in enumerate(quebrar_em_chunks(doc["texto"]))
    ]
    colecao().delete_many({})
    if registros:
        colecao().insert_many(registros)
    return len(registros)
