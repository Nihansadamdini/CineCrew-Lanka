from urllib.parse import quote_plus
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "CineCrew Lanka"
    APP_ENV: str = "development"
    DEBUG: bool = True

    FRONTEND_URL: str = "http://localhost:4200"

    DATABASE_HOST: str = "localhost"
    DATABASE_PORT: int = 3306
    DATABASE_NAME: str = "cinecrew_lanka"
    DATABASE_USER: str = "root"
    DATABASE_PASSWORD: str = ""

    SECRET_KEY: str = "change-me"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    PASSWORD_RESET_EXPIRE_MINUTES: int = 30
    POLICY_VERSION: str = "1.0"

    # Email (SMTP). If SMTP_HOST is empty, emails are printed in the terminal (development mode)
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = "no-reply@cinecrew.lk"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def DATABASE_URL(self) -> str:
        password = quote_plus(self.DATABASE_PASSWORD)
        return (
            f"mysql+pymysql://{self.DATABASE_USER}:{password}"
            f"@{self.DATABASE_HOST}:{self.DATABASE_PORT}/{self.DATABASE_NAME}"
        )


settings = Settings()