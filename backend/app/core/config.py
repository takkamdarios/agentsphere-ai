"""Application settings loaded from environment variables."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "AgentSphere AI"
    app_env: str = "development"
    app_url: str = "http://localhost:3000"
    api_url: str = "http://localhost:8000"
    organization_id: str = "eurotrans-demo"

    # Prefer PostgreSQL in Compose/Kubernetes. SQLite enables offline local slice.
    database_url: str = "sqlite+aiosqlite:///./agentsphere.dev.db"
    database_url_sync: str = "sqlite:///./agentsphere.dev.db"
    redis_url: str = "redis://localhost:6379/0"

    jwt_secret: str = "change-me-to-a-long-random-secret"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    demo_admin_email: str = "admin@eurotrans.example"
    demo_admin_password: str = "ChangeMeAdmin123!"
    demo_user_email: str = "manager@eurotrans.example"
    demo_user_password: str = "ChangeMeUser123!"

    # Local default prefers Ollama when available; CI should set LLM_PROVIDER=mock.
    llm_provider: str = "ollama"
    grok_api_key: str = ""
    grok_base_url: str = "https://api.x.ai/v1"
    grok_model: str = "grok-4"
    openai_compat_api_key: str = ""
    openai_compat_base_url: str = ""
    openai_compat_model: str = ""
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:latest"

    agent_max_steps: int = 20
    agent_timeout_seconds: int = 120
    agent_max_tokens: int = 8000
    agent_max_cost_usd: float = 0.50

    mcp_server_host: str = "127.0.0.1"
    mcp_server_port: int = 8100

    prometheus_enabled: bool = True


@lru_cache
def get_settings() -> Settings:
    return Settings()
