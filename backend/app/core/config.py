from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # ─── Oracle ───
    ORA_USER: str
    ORA_PWD: str
    ORA_HOST: str = "localhost"
    ORA_PORT: int = 1521
    ORA_SERVICE: str = "XE"

    # ─── FatSecret ───
    FAT_KEY: str
    FAT_SECRET: str

    # ─── Kakao ───
    KAKAO_REST_KEY: str
    KAKAO_JS_KEY: str | None = None

    # ─── JWT ───
    JWT_SECRET: str = "super-secret-key"
    ACCESS_EXPIRE_MIN: int = 60

    OPENAI_API_KEY: str

    COHERE_API_KEY: str

    REDIS_URL: str = "redis://localhost:6379/0"

    # Pydantic-settings v2 style
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()        # 전역 인스턴스