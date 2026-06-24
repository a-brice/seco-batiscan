"""Rules engine: building profile -> context fields -> applicable obligations.

This is the piece the notebook does not have. It (1) derives the `rules.yaml`
context fields from the 3D profile, (2) evaluates every obligation's `when` block
against that context, and (3) returns the matching obligations with their citations.
"""

import operator
from pathlib import Path

import yaml

from ..config import get_settings
from ..logger import get_logger
from ..schemas.building import BuildingMetrics
from ..schemas.rules import Obligation, RuleContext

log = get_logger()

_OPS = {
    "==": operator.eq,
    "!=": operator.ne,
    ">=": operator.ge,
    "<=": operator.le,
    ">": operator.gt,
    "<": operator.lt,
    "in": lambda a, b: a in b,
}

_UNARY = {
    "is_true": bool,
    "is_false": lambda v: not bool(v),
}


def load_rules(path: str | Path | None = None) -> list[dict]:
    path = path or get_settings().rules_path
    with open(path, encoding="utf-8") as f:
        rules = yaml.safe_load(f) or []
    log.info("Loaded %d obligations from %s", len(rules), path)
    return rules


def derive_context(
    metrics: BuildingMetrics | None,
    *,
    extinction_automatique: bool = False,
    construction_biosourcee: bool = False,
    regime_bureaux: bool = False,
    regime_residentiel_mixte: bool = False,
    nb_unites_exploitation: int | None = None,
) -> RuleContext:
    """Map a building profile + use inputs to the rule-engine context.

    Height drives the regulatory category and sub-type:
      - bas   (<=7 m): A if a single storey, else B
      - moyen (7-22 m): no sub-type
      - eleve (>22 m): A (22-30) | B (30-60) | C (>60)
    The `regime_*` flags and unit count are use-of-building inputs supplied by the
    caller; they cannot be inferred from geometry.
    """
    categorie: str | None = None
    sous_type: str | None = None
    height = metrics.height_m if metrics else None

    if height is not None:
        if height <= 7:
            categorie = "bas"
            sous_type = "A" if (metrics.estimated_storeys or 1) <= 1 else "B"
        elif height <= 22:
            categorie = "moyen"
        else:
            categorie = "eleve"
            sous_type = "A" if height <= 30 else "B" if height <= 60 else "C"

    return RuleContext(
        categorie_hauteur=categorie,
        sous_type=sous_type,
        hauteur_m=height,
        extinction_automatique=extinction_automatique,
        construction_biosourcee=construction_biosourcee,
        regime_bureaux=regime_bureaux,
        regime_residentiel_mixte=regime_residentiel_mixte,
        nb_unites_exploitation=nb_unites_exploitation,
    )


def _eval_node(node, ctx: dict) -> bool:
    """Recursively evaluate a `when` node (dict with all/any, or a condition list)."""
    if isinstance(node, dict):
        if "all" in node:
            return all(_eval_node(c, ctx) for c in node["all"])
        if "any" in node:
            return any(_eval_node(c, ctx) for c in node["any"])
        raise ValueError(f"Unknown condition group: {list(node)}")

    # Condition list: [field, unary_op] or [field, op, value]
    if len(node) == 2:
        field, op = node
        fn = _UNARY.get(op)
        if fn is None:
            raise ValueError(f"Unknown unary operator: {op!r}")
        return fn(ctx.get(field))

    field, op, value = node
    actual = ctx.get(field)
    if actual is None:
        return False
    fn = _OPS.get(op)
    if fn is None:
        raise ValueError(f"Unknown operator: {op!r}")
    try:
        return fn(actual, value)
    except TypeError:
        return False


def evaluate(rules: list[dict], context: RuleContext) -> list[Obligation]:
    """Return the obligations whose `when` condition matches the context."""
    ctx = context.model_dump()
    out: list[Obligation] = []
    for rule in rules:
        when = rule.get("when")
        if when is None or _eval_node(when, ctx):
            out.append(
                Obligation(
                    id=rule["id"],
                    domaine=rule["domaine"],
                    titre=rule["titre"],
                    obligation=(rule.get("obligation") or "").strip(),
                    reference=rule.get("reference", {}),
                )
            )
    log.info("%d/%d obligations applicable", len(out), len(rules))
    return out
