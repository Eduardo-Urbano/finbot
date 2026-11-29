"""Vetorização TF-IDF e similaridade por cosseno para a busca RAG."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

STOPWORDS = """a o as os um uma de da do das dos e em no na nos nas para por com que se ao aos
ou mais como mas seu sua seus suas ele ela isso esse essa este esta qual quais quando onde
quem foi ser sao estao ter tem ha""".split()


def tfidf(textos: list[str], pergunta: str) -> tuple[np.ndarray, np.ndarray]:
    """Transforma os chunks e a pergunta em vetores com o mesmo vocabulário."""
    vetorizador = TfidfVectorizer(
        strip_accents="unicode",
        lowercase=True,
        stop_words=STOPWORDS,
    )
    matriz = vetorizador.fit_transform(textos).toarray()
    vetor = vetorizador.transform([pergunta]).toarray()[0]
    return matriz, vetor


def similaridade_cosseno(vetor: np.ndarray, matriz: np.ndarray) -> np.ndarray:
    """Calcula a similaridade entre a pergunta e cada chunk (0 a 1)."""
    normas = np.linalg.norm(matriz, axis=1) * np.linalg.norm(vetor)
    return (matriz @ vetor) / np.where(normas == 0, 1, normas)
