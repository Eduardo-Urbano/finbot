"""Indexa documentos/ no MongoDB e executa uma busca de demonstração.

Execute com: python -m scripts.indexar
"""
from app.rag.busca import buscar
from app.rag.indexador import indexar

quantidade = indexar()
print(f"Chunks indexados: {quantidade}")
for resultado in buscar("Quanto de imposto pago no CDB depois de 2 anos?"):
    print(f"\n[{resultado['fonte']}] nota={resultado['nota']}\n{resultado['trecho'][:200]}...")
