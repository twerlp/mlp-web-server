from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    mongodb_uri: str
    mongodb_database: str = "music_library"
    app_host: str = "0.0.0.0"
    app_port: int = 8000


settings = Settings()
