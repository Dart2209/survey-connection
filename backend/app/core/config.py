from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Survey Connection API"
    environment: str = "development"
    database_url: str = "sqlite:///./survey_connection.db"
    jwt_secret: str = "change-this-development-secret"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 30
    refresh_token_days: int = 7
    allowed_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    super_admin_email: str = ""
    super_admin_password: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
