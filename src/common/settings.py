from pathlib import Path
from pydantic import Field, AliasChoices
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    ollama_base_url: str = Field(
        default="http://localhost:11434/v1",
        validation_alias=AliasChoices("OLLAMA_BASE_URL", "ollama_base_url"),
    )
    ollama_model: str = Field(
        default="phi3:3.8b",
        validation_alias=AliasChoices("OLLAMA_MODEL", "ollama_model"),
    )
    data_dir: Path = Path("data")
    sqlite_path: Path = data_dir / "app.db"
    max_results_default: int = 5
    max_results_hard_limit: int = 100

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)

settings = Settings()
