"""Rules-engine models: obligation, its citation, and the evaluation context."""

from pydantic import BaseModel


class Reference(BaseModel):
    texte: str | None = None
    article: str | None = None
    eli: str | None = None


class Obligation(BaseModel):
    id: str
    domaine: str
    titre: str
    obligation: str
    reference: Reference


class RuleContext(BaseModel):
    """The fields `rules.yaml` conditions are evaluated against.

    `categorie_hauteur`/`sous_type`/`hauteur_m` are derived from the 3D profile;
    the `regime_*` flags and `nb_unites_exploitation` are use-of-building inputs
    that cannot be inferred from geometry and are supplied by the caller.
    """

    categorie_hauteur: str | None = None  # "bas" | "moyen" | "eleve"
    sous_type: str | None = None          # "A" | "B" | "C"
    hauteur_m: float | None = None
    extinction_automatique: bool = False
    construction_biosourcee: bool = False
    regime_bureaux: bool = False
    regime_residentiel_mixte: bool = False
    nb_unites_exploitation: int | None = None
