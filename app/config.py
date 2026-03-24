from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Soundverse Play API"
    app_env: str = "development"
    app_port: int = 8000
    debug: bool = True
    database_url: str
    cors_origins: str = "*"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
