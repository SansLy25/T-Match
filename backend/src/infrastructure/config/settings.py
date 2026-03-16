from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_DIR = Path(__file__).resolve().parents[4]
BACKEND_DIR = REPO_DIR / "backend"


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
    ML_REGISTER_USERS_BATCH_PATH: str = "/v2/users/register/batch"
    ML_INGEST_PATH: str = "/v2/ingest/transactions/batch"
    ML_RECOMMENDATIONS_PATH: str = "/v2/inference"
    ML_EVENTS_PATH: str = "/v2/ingest/interactions/event"
    ML_REQUEST_TIMEOUT_SECONDS: float = 5.0
    ML_PHOTO_BASE_URL: str = "https://files.local"

    FIREBASE_CREDENTIALS_PATH: str = "fsm_creds.json"

    RECOMMENDATIONS_FEED_SIZE: int = 15
    RECOMMENDATIONS_ML_TOP_K: int = 15
    REPORT_RESTRICTION_THRESHOLD: int = 5
    REPORT_RESTRICTION_WINDOW_MINUTES: int = 10

    SEED_DEMO_USERS_ON_STARTUP: bool = True
    SEED_DEMO_USERS_COUNT: int = 1000
    SEED_DEMO_USERS_PASSWORD: SecretStr = SecretStr("Password123!")
    SEED_DEMO_USERS_REGISTER_IN_ML: bool = True
    SEED_DEMO_USERS_ML_CONCURRENCY: int = 20
    SEED_DEMO_USERS_ML_BATCH_SIZE: int = 200

    @property
    def database_url(self) -> SecretStr:
        return SecretStr(f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD.get_secret_value()}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}")

    @property
    def firebase_credentials_path(self) -> Path | None:
        raw_path = self.FIREBASE_CREDENTIALS_PATH.strip()
        if not raw_path:
            return None

        credentials_path = Path(raw_path)
        if not credentials_path.is_absolute():
            credentials_path = BACKEND_DIR / credentials_path

        return credentials_path if credentials_path.exists() else None




settings = Settings()  # pyright: ignore[reportCallIssue]
