"""LLM write-up of the dossier (OpenRouter via httpx).

Produces a readable prose summary of the pre-assessment. Constrained to only use
figures present in the structured data — it must not invent numbers. Returns None
when no API key is configured, so the dossier endpoint still works without an LLM.
"""

import json

import httpx

from ..config import get_settings
from ..logger import get_logger

log = get_logger()

_SYSTEM = (
    "Tu es un assistant technique pour des experts du bâtiment chez SECO Luxembourg. "
    "À partir des DONNÉES STRUCTURÉES d'une pré-évaluation de bâtiment, rédige une "
    "synthèse claire et professionnelle en français.\n"
    "Règles strictes :\n"
    "- N'utilise QUE les chiffres et faits présents dans les données fournies. "
    "N'invente jamais une valeur (surface, hauteur, étages, référence légale).\n"
    "- Si une donnée est absente (null), dis-le explicitement plutôt que d'estimer.\n"
    "- Cite les obligations avec leur référence légale (texte + article) telles que "
    "fournies.\n"
    "- Reste factuel : c'est une aide à la décision pour un expert, pas un avis "
    "définitif de conformité."
)


async def write_dossier(payload: dict) -> str | None:
    """Generate the prose dossier from the structured payload, or None if disabled."""
    settings = get_settings()
    if not settings.openrouter_api_key:
        log.warning("No OpenRouter API key configured; skipping LLM write-up.")
        return None

    user_content = (
        "DONNÉES STRUCTURÉES (source de vérité, ne rien inventer) :\n\n"
        + json.dumps(payload, ensure_ascii=False, indent=2)
        + "\n\nRédige la synthèse de pré-évaluation."
    )

    limit = settings.llm_max_input_chars
    if len(user_content) > limit:
        log.warning(
            "Truncating user_content from %d to %d chars",
            len(user_content),
            limit,
        )
        user_content = user_content[:limit] + "\n\n[Contenu tronqué — le payload dépassait la limite.]"

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(
                f"{settings.llm_base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.openrouter_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": settings.llm_model,
                    "max_tokens": settings.llm_max_tokens,
                    "messages": [
                        {"role": "system", "content": _SYSTEM},
                        {"role": "user", "content": user_content},
                    ],
                },
            )
            resp.raise_for_status()
            data = resp.json()
    except httpx.HTTPStatusError as e:
        log.error("LLM write-up failed (HTTP %s): %s", e.response.status_code, e)
        return None
    except Exception as e:  # noqa: BLE001 - any transport error degrades gracefully
        log.error("LLM write-up failed: %s", e)
        return None

    return data["choices"][0]["message"]["content"]
