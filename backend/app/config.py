"""Application settings, loaded from environment / .env (prefix BATISCAN_)."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="BATISCAN_", extra="ignore"
    )

    # --- Public data sources ---
    geocode_url: str = "https://apiv3.geoportail.lu/geocode/search"
    wms_url: str = "https://wms.geoportail.lu/opendata/service"
    http_timeout: int = 15

    # --- WMS layers ---
    parcel_layer: str = "PCN"
    ortho_layer: str = "ortho_latest"

    # --- BATI3D CityGML source (per-commune .gml) ---
    gml_path: Path = _BACKEND_DIR.parent / "data/act2023v2-bati3d-bertrange/ACT2023v2_bati3d_Bertrange.gml"

    # --- Rules catalogue ---
    rules_path: Path = _BACKEND_DIR / "rules.yaml"

    # --- Profiling ---
    storey_height_m: float = 3.0

    # --- LLM write-up (OpenRouter, OpenAI-compatible API) ---
    openrouter_api_key: str | None = None
    llm_base_url: str = "https://openrouter.ai/api/v1"
    llm_model: str = "openai/gpt-4o"
    llm_max_tokens: int = 2000
    llm_max_input_chars: int = 20000

    # --- Environment ---
    env: str = "development"  # "development" | "production"

    # --- Rate limiting (slowapi string, e.g. "2/minute", "1/second") ---
    llm_rate_limit: str = "2/minute"

    # --- CORS ---
    cors_origins: list[str] = ["http://localhost:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
