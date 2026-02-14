from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Medical Voice Agent"
    api_prefix: str = "/api"
    database_url: str = "sqlite:///./medical_voice_agent.db"
    twilio_sender_id: str | None = None
    sendgrid_sender_email: str | None = None
    allow_origins: list[str] = ["http://localhost:5173"]

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
