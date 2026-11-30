from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    tavily_api_key: str = ""
    serper_api_key: str = ""
    search_provider: str = "tavily"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    openai_base_url: str | None = None
    max_search_results: int = 6
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
