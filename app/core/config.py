from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "One-Person Company Control Plane"
    app_env: str = "development"
    api_prefix: str = "/api/v1"
    default_company_id: str = "default"
    state_store_backend: str = "memory"

    postgres_dsn: str = "postgresql://postgres:postgres@postgres:5432/multi_agent_company"
    redis_url: str = "redis://redis:6379/0"
    vector_db_url: str = "http://qdrant:6333"
    object_store_endpoint: str = "http://minio:9000"
    object_store_access_key: str = "minioadmin"
    object_store_secret_key: str = "minioadmin"
    feishu_bot_apps_json: str = "[]"
    feishu_verification_token: str = ""
    feishu_encrypt_key: str = ""
    feishu_send_max_attempts: int = 3
    feishu_send_retry_backoff_seconds: float = 0.4
    feishu_stream_enabled: bool = False
    feishu_stream_chunk_chars: int = 260
    feishu_stream_chunk_delay_seconds: float = 0.12
    feishu_visible_handoff_turn_limit: int = 40
    openclaw_model_config_path: str = "docs/development-plan/openclaw-model-config.json"
    openclaw_runtime_mode: str = "gateway"
    openclaw_gateway_base_url: str = "http://openclaw-gateway:18789"
    openclaw_gateway_token: str = ""
    openclaw_gateway_api_key: str = ""
    openclaw_gateway_timeout_seconds: int = 90
    openclaw_gateway_max_idle_seconds: int = 300
    openclaw_gateway_max_total_seconds: int = 1800
    openclaw_runtime_home: str = ".runtime/openclaw/home"
    openclaw_gateway_host_port: int = 18789
    openclaw_visible_follow_up_limit: int = 3
    openclaw_control_ui_auto_pair_local: bool = True

    feishu_phase_discussion_enabled: bool = True
    feishu_phase_max_turns_per_phase: int = 10
    feishu_phase_max_phases: int = 5
    feishu_phase_plan_retry_enabled: bool = True
    feishu_phase_turn_extension_budget: int = 5
    feishu_quick_ack_enabled: bool = True
    feishu_quick_ack_max_tokens: int = 120
    feishu_auto_clear_session_on_source: bool = True
    # When True, the HTTP /events webhook schedules processing in the background
    # and returns 200 immediately (fire-and-forget) so Feishu's ack timeout is
    # never exceeded by long phase discussions. Default False keeps the
    # synchronous response body that the HTTP test path relies on. Production
    # uses the long-connection path (handle_payload) and is unaffected either way.
    feishu_webhook_async_enabled: bool = False

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
