from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "SmartED_AI"
    db_user: str = "postgres"
    db_password: str = ""

    # Groq
    groq_api_key: str
    groq_model: str = "llama-3.3-70b-versatile"

    # Tavily
    tavily_api_key: str = ""

    # App
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    debug: bool = False

    # Admin
    admin_secret_key: str = "change-me-in-production"

    # Feature flags
    maya_enabled: bool = True

    # CORS
    allowed_origins: str = "http://localhost:3000"

    @property
    def origins_list(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",")]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
