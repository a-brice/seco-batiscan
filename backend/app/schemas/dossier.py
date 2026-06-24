"""Dossier: the unified pre-assessment (profile + obligations + write-up)."""

from pydantic import BaseModel, Field

from .building import BuildingMetrics
from .parcel import Parcel
from .rules import Obligation, RuleContext


class DossierRequest(BaseModel):
    address: str = Field(..., examples=["10, Rue de Luxembourg, 8077 Bertrange, Luxembourg"])

    # Use-of-building inputs that refine which obligations apply (not derivable
    # from geometry). All optional; defaults are conservative.
    regime_bureaux: bool = False
    regime_residentiel_mixte: bool = False
    extinction_automatique: bool = False
    construction_biosourcee: bool = False
    nb_unites_exploitation: int | None = None

    # LLM report is opt-in because it can take several minutes.
    generate_llm_report: bool = False


class Dossier(BaseModel):
    adresse: str
    lon: float
    lat: float
    easting: float
    northing: float
    geocode_confiance: str

    parcelle_pcn: Parcel | None = None
    bati3d: BuildingMetrics | None = None

    contexte: RuleContext
    obligations: list[Obligation]
    redaction: str | None = None  # LLM write-up; None if no API key configured
