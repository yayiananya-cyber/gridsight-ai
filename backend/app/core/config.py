from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(".env", "../.env"), extra="ignore")
    gridsight_database_url: str = "sqlite:///./gridsight.db"
    gridsight_data_dir: str = "generated"
    openai_api_key: str = ""
    openai_vision_model: str = "gpt-4o-mini"

settings = Settings()
DATA_DIR = Path(settings.gridsight_data_dir).resolve()
DATA_DIR.mkdir(parents=True, exist_ok=True)

