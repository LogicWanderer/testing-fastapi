from typing import Optional
from pydantic import Field, AnyUrl
from pydantic_settings import BaseSettings
from pydantic import ConfigDict

class Settings(BaseSettings):
    # Prefer a single DATABASE_URL if provided (asyncpg style)
    DATABASE_URL: Optional[str] = Field(None, env="DATABASE_URL")

    # Individual postgres env vars (common .env names)
    POSTGRES_USER: Optional[str] = Field(None, env="POSTGRES_USER")
    POSTGRES_PASSWORD: Optional[str] = Field(None, env="POSTGRES_PASSWORD")
    POSTGRES_DB: Optional[str] = Field(None, env="POSTGRES_DB")
    POSTGRES_HOST: str = Field("localhost", env="POSTGRES_HOST")
    POSTGRES_PORT: int = Field(5432, env="POSTGRES_PORT")

    # App secrets / JWT settings
    SECRET_KEY: str = Field(..., env="SECRET_KEY")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(15, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(30, env="REFRESH_TOKEN_EXPIRE_DAYS")

    # pydantic v2 config: load .env and ignore extra env vars
    model_config = ConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def SQLALCHEMY_DATABASE_URL(self) -> str:
        """
        Canonical DB URL used by SQLAlchemy (asyncpg). Prefer explicit DATABASE_URL,
        otherwise build from POSTGRES_* parts.
        """
        if self.DATABASE_URL:
            return self.DATABASE_URL
        if not (self.POSTGRES_USER and self.POSTGRES_PASSWORD and self.POSTGRES_DB):
            raise ValueError(
                "Either DATABASE_URL or POSTGRES_USER/POSTGRES_PASSWORD/POSTGRES_DB must be provided"
            )
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:"
            f"{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

# instantiate settings for easy import
settings = Settings()