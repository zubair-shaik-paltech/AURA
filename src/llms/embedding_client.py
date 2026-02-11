import numpy as np
from huggingface_hub import InferenceClient
from langchain.embeddings.base import Embeddings
from src.core.llm_settings import get_llm_runtime_settings


class EmbeddingClient(Embeddings):
    def __init__(self):
        settings = get_llm_runtime_settings()

        self.api_token = settings["huggingface_api_key"]
        self.model = settings["embeddings"].embedding_model  # e.g. "intfloat/e5-small"

        if not self.api_token:
            raise ValueError("HuggingFace API key is not set in .env")

        if not self.model:
            raise ValueError("Embedding model is not set in settings")

        # Official HF client – handles routing internally
        self.client = InferenceClient(
            api_key=self.api_token
        )

    def embed_documents(self, texts):
        return [self._embed(text) for text in texts]

    def embed_query(self, text):
        return self._embed(text)

    import numpy as np

    def _embed(self, text):
        try:
            embedding = self.client.feature_extraction(
                text,
                model=self.model
            )
        except Exception as e:
            raise RuntimeError(f"HuggingFace embedding failed: {e}")

        # 🔧 FIX: handle numpy arrays
        if isinstance(embedding, np.ndarray):
            return embedding.tolist()

        if isinstance(embedding, list) and len(embedding) > 0:
            if isinstance(embedding[0], list):
                return embedding[0]
            return embedding

        raise ValueError(f"Unexpected embedding format: {embedding}")