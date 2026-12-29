from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    MODE: str = "development"
    ALLOW_ORIGINS: list[str] = ["http://localhost:3000"]

    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USERNAME: str
    POSTGRES_PASSWORD: str
    POSTGRES_DATABASE: str
    POSTGRES_SSLMODE: bool = False
    POSTGRES_CHANNEL_BINDING: bool = False

    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: str
    REDIS_DECODE_RESPONSE: bool = True
    REDIS_ENABLE_SSL: bool = False

    # sse: seconds
    SSE_PING_INTERVAL: int = 30
    OPEN_API_TOKEN_URL: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()
