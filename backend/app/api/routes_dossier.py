"""POST /dossier — full pre-assessment: profile + obligations + LLM write-up."""

from fastapi import APIRouter, Request, Response

from ..api.deps import SettingsDep
from ..config import get_settings
from ..limiter import limiter
from ..schemas.dossier import Dossier, DossierRequest
from ..services import citygml, geocoding, llm, rules_engine, wms
from ..services.pdf import render_dossier_pdf

router = APIRouter(tags=["dossier"])


def _build_dossier(payload: DossierRequest, settings) -> Dossier:
    geo = geocoding.geocode(payload.address)
    parcel = wms.get_feature_info(settings.parcel_layer, geo.easting, geo.northing)
    metrics = citygml.profile_building(settings.gml_path, geo.lon, geo.lat)

    context = rules_engine.derive_context(
        metrics,
        extinction_automatique=payload.extinction_automatique,
        construction_biosourcee=payload.construction_biosourcee,
        regime_bureaux=payload.regime_bureaux,
        regime_residentiel_mixte=payload.regime_residentiel_mixte,
        nb_unites_exploitation=payload.nb_unites_exploitation,
    )
    obligations = rules_engine.evaluate(rules_engine.load_rules(), context)

    dossier = Dossier(
        adresse=geo.address,
        lon=geo.lon,
        lat=geo.lat,
        easting=geo.easting,
        northing=geo.northing,
        geocode_confiance=f"ratio {geo.ratio} / accuracy {geo.accuracy}",
        parcelle_pcn=parcel,
        bati3d=metrics,
        contexte=context,
        obligations=obligations,
    )
    return dossier


@router.post("/dossier", response_model=Dossier)
@limiter.limit(lambda: get_settings().llm_rate_limit)
async def build_dossier(
    request: Request, payload: DossierRequest, settings: SettingsDep
) -> Dossier:
    dossier = _build_dossier(payload, settings)
    if payload.generate_llm_report:
        dossier.redaction = await llm.write_dossier(
            dossier.model_dump(exclude={"redaction"})
        )
    return dossier


@router.post("/dossier/pdf")
@limiter.limit(lambda: get_settings().llm_rate_limit)
async def build_dossier_pdf(
    request: Request, payload: DossierRequest, settings: SettingsDep
) -> Response:
    dossier = _build_dossier(payload, settings)
    if payload.generate_llm_report:
        dossier.redaction = await llm.write_dossier(
            dossier.model_dump(exclude={"redaction"})
        )
    pdf_bytes = render_dossier_pdf(dossier)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="batiscan_dossier.pdf"'},
    )
