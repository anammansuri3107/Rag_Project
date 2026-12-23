"""
embedder.py
STEP 3: Embeddings.
An embedding turns a sentence into a list of numbers. Sentences with similar
meaning get similar numbers, so we can compare meaning using math.
"""
from sentence_transformers import SentenceTransformer
from config import EMBEDDING_MODEL

_model = None  # we load the model only once (first use), because loading is slow


def get_model():
    """Load the embedding model if it is not loaded yet."""
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model


def embed_texts(texts):
    """Convert a list of texts into a list of embeddings (number lists)."""
    return get_model().encode(texts, normalize_embeddings=True).tolist()
