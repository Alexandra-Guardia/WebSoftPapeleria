from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]  #Path(__file__).resolve toma la ubicación real del archivo

class Settings(BaseSettings):
    APP_NAME: str = "WebSoft Papeleria API"
    DBADMIN_URL: SecretStr
    DBVENDEDOR_URL: SecretStr
    DBVISTA_URL: SecretStr
    JWT_SECRET_KEY: SecretStr
    JWT_ALGORITHM: str 
    JWT_EXPIRE_MINUTES: int 
    CORS_ORIGINS: list[str] = ["http://localhost:5173"]

    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env")


settings = Settings()