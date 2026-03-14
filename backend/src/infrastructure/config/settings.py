from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[3]
REPO_DIR = Path(__file__).resolve().parents[4]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=REPO_DIR / ".env",
        extra="ignore",
    )

    POSTGRES_HOST: str
    POSTGRES_PORT: int
    POSTGRES_USER: str
    POSTGRES_PASSWORD: SecretStr
    POSTGRES_DB: str
    POSTGRES_ECHO: bool = False

    JWT_SECRET: SecretStr = SecretStr("secret")
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_SECONDS: int = 3600
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    MINIO_ENDPOINT: str
    MINIO_ROOT_USER: str
    MINIO_ROOT_PASSWORD: str
    MINIO_BUCKET: str
    MINIO_HOST: str
    HOST_NAME: str

    ML_SERVICE_URL: str
    ML_REGISTER_USER_PATH: str = "/v2/users/register"
    ML_INGEST_PATH: str = "/v2/ingest/transactions/batch"
    ML_RECOMMENDATIONS_PATH: str = "/v2/inference"
    ML_REQUEST_TIMEOUT_SECONDS: float = 5.0
    ML_PHOTO_BASE_URL: str = "https://files.local"

    RECOMMENDATIONS_FEED_SIZE: int = 15
    RECOMMENDATIONS_ML_TOP_K: int = 50

    SEED_DEMO_USERS_ON_STARTUP: bool = True
    SEED_DEMO_USERS_COUNT: int = 150
    SEED_DEMO_USERS_PASSWORD: SecretStr = SecretStr("Password123!")
    SEED_DEMO_USERS_REGISTER_IN_ML: bool = True
    SEED_DEMO_USERS_ML_CONCURRENCY: int = 20

    @property
    def database_url(self) -> SecretStr:
        return SecretStr(
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD.get_secret_value()}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    @property
    def seed_demo_users_data_path(self) -> Path:
        return BACKEND_DIR / "src" / "infrastructure" / "bootstrap" / "demo_users_data.json"


settings = Settings()  # pyright: ignore[reportCallIssue]
