from pydantic import BaseModel
import yaml
import os
from typing import Optional
from src.core.base_settings import BaseEnvSettings


class EmbeddingConfig(BaseModel):
    provider: str = "huggingface"
    embedding_model: str = "BAAI/bge-base-en-v1.5"
    embedding_model_url: str = f"https://router.huggingface.co/hf-inference/feature-extraction/sentence-transformers/all-mpnet-base-v2"
    

class LLMConfig(BaseModel):
    provider: str = "huggingface"
    model: str = ""
    temperature: float = 0.2
    max_tokens: int = 1024


class RootLLMSettings(BaseModel):
    llm: LLMConfig = LLMConfig()
    embeddings: EmbeddingConfig = EmbeddingConfig()


def load_llm_settings(yaml_path: str = "config/llm_config.yaml") -> RootLLMSettings:
    if not os.path.exists(yaml_path):
        return RootLLMSettings()

    with open(yaml_path, "r") as f:
        data = yaml.safe_load(f) or {}

    return RootLLMSettings(**data)


def get_llm_runtime_settings():
    """
    Combines YAML + ENV
    """
    yaml_settings = load_llm_settings()
    env_settings = BaseEnvSettings()

    return {
        "llm": yaml_settings.llm,
        "embeddings": yaml_settings.embeddings,
        "huggingface_api_key": env_settings.huggingface_api_key,
        "openai_api_key": env_settings.openai_api_key,
        "groq_api_key": env_settings.groq_api_key
    }