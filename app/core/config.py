from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Financial AI Platform"
    app_version: str = "0.1.0"
    environment: str = "development"
    debug: bool = False

    # LLM configuration
    llm_provider: str = "fake"
    llm_model: str = "openai/gpt-5.4-nano"
    llm_api_key: str = ""
    llm_base_url: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


settings = Settings()