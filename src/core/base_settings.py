from pathlib import Path
from pydantic_settings import BaseSettings


class BaseEnvSettings(BaseSettings):
    # API Keys
    huggingface_api_key: str | None = None
    groq_api_key: str | None = None
    openai_api_key: str | None = None

    LLM_Model: str = "llama-3.3-70b-versatile"
    temerature: float = 0.2
    timeout : int = 30

    # paths
    prompts_path: Path = Path("src/resources/prompts")


    class Config:
        env_file = Path(__file__).resolve().parents[2] / ".env"
        env_file_encoding = "utf-8"

settings = BaseEnvSettings()