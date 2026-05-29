from typing import Optional
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger("embeddings")


class EmbeddingService:
    _model = None
    _client = None

    @classmethod
    async def get_model(cls):
        if cls._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                cls._model = SentenceTransformer("all-MiniLM-L6-v2")
                logger.info("embedding_model_loaded", model="all-MiniLM-L6-v2")
            except Exception as e:
                logger.warning("embedding_model_load_failed", error=str(e))
                cls._model = "fallback"
        return cls._model

    @classmethod
    async def embed_text(cls, text: str) -> list[float]:
        model = await cls.get_model()
        if model == "fallback":
            return [0.0] * settings.VECTOR_DIMENSION
        embedding = model.encode(text, normalize_embeddings=True)
        return embedding.tolist()

    @classmethod
    async def embed_batch(cls, texts: list[str]) -> list[list[float]]:
        model = await cls.get_model()
        if model == "fallback":
            return [[0.0] * settings.VECTOR_DIMENSION for _ in texts]
        embeddings = model.encode(texts, normalize_embeddings=True)
        return [emb.tolist() for emb in embeddings]
