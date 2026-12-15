from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "FastAPI App"
    debug: bool = True
    log_level: str = "INFO"
    secret_key: str = ""
    JWT_SECRET_KEY: str = "some_secret_key_for_jwt_signing_"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
