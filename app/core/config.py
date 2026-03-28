from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    BOT_TOKEN: str
    CHAT_ID: str
    ADMIN_USERNAME: str
    ADMIN_PASSWORD: str
    SESSION_SECRET: str

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()