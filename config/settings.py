from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "Estoque e Vendas API"
    debug: bool = False
    environment: str = "development"
    database_url: str = "sqlite:///./data/estoque.db"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"
    api_key: str = ""
    cors_origins: str = "*"
    jwt_secret: str = ""
    admin_user: str = ""
    admin_pass: str = ""
    jwt_expire_minutes: int = 60

    model_config = SettingsConfigDict(env_file=".env")


@lru_cache
def get_settings() -> Settings:
    return Settings()

