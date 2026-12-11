from pydantic_settings import BaseSettings


class CoreSettings(BaseSettings):
    DEBUG: bool = False
    SENTRY_DNS: str


class BetterStackSettings(BaseSettings):
    BS_TOKEN: str
    BS_ID: str
    BS_HOST: str


class PostgreSQLSettings(BaseSettings):
    POSTGRES_PORT: int = 5432
    POSTGRES_HOST: str
    POSTGRES_DB: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str

    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@"
            f"{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )


class JWTSettings(BaseSettings):
    JWT_SECRET: str
    JWT_ALGORITHM: str


class RedisSettings(BaseSettings):
    REDIS_USERNAME: str
    REDIS_PASSWORD: str
    REDIS_INTERNAL_PORT: int
    REDIS_HOST: str


class S3(BaseSettings):
    # S3-compatible storage. Generate a credential to fill in the key ID + secret.
    AWS_ENDPOINT_URL_S3: str
    AWS_ACCESS_KEY_ID: str
    AWS_SECRET_ACCESS_KEY: str
    AWS_REGION: str


class Settings(
    CoreSettings,
    BetterStackSettings,
    PostgreSQLSettings,
    JWTSettings,
    RedisSettings,
    S3,
):
    pass


settings = Settings()
