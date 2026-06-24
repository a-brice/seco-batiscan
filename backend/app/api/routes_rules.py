"""GET /rules — inspect the raw obligations catalogue."""

from fastapi import APIRouter, Query

from ..services import rules_engine

router = APIRouter(tags=["rules"])


@router.get("/rules")
def list_rules(domaine: str | None = Query(None, description="Filter by domain")) -> list[dict]:
    rules = rules_engine.load_rules()
    if domaine:
        rules = [r for r in rules if r.get("domaine") == domaine]
    return rules
