"""Meaning-based search. The embedding model runs inside Python with the fastembed library."""
import math
from functools import lru_cache


@lru_cache(maxsize=1)
def get_model():
    """The library's default model (downloaded once). None if it cannot be loaded."""
    try:
        from fastembed import TextEmbedding
        return TextEmbedding()
    except Exception:  # not installed, or no internet for the download
        return None


def embed(texts):
    """One vector (list of numbers) per text."""
    model = get_model()
    if model is None:
        raise RuntimeError("no embedding model")
    return [vector.tolist() for vector in model.embed(list(texts))]


@lru_cache(maxsize=2)
def section_vectors(texts):
    """Sections are embedded once and remembered."""
    return embed(texts)


def cosine(a, b):
    return sum(x * y for x, y in zip(a, b)) / (math.hypot(*a) * math.hypot(*b))


def embedding_search(question, sections, k=3):
    """Return the k sections closest in meaning to the question."""
    vectors = section_vectors(tuple(f"{s['section']}\n{s['text']}" for s in sections))
    query = embed([question])[0]
    order = sorted(range(len(sections)), key=lambda i: cosine(query, vectors[i]), reverse=True)
    return [sections[i] for i in order[:k]]
