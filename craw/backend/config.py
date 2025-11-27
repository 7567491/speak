from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Database
    database_url: str = "sqlite:///./data/competitor_analysis.db"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Kimi API
    kimi_api_key: str = ""
    kimi_api_base: str = "https://api.moonshot.cn/v1"

    # API
    api_port: int = 38888
    api_host: str = "0.0.0.0"

    # CORS
    cors_origins: list = [
        "http://localhost:5173",
        "http://localhost:8080",
        "https://speak.linapp.fun",
        "http://speak.linapp.fun"
    ]

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings():
    return Settings()
