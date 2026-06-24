"""Cadastral parcel (PCN WMS GetFeatureInfo result).

PCN returns a flat set of attributes whose keys can vary, so unknown fields are
allowed through. The commonly present ones are typed for convenience.
"""

from pydantic import BaseModel, ConfigDict


class Parcel(BaseModel):
    model_config = ConfigDict(extra="allow")

    name: str | None = None
    gid: str | None = None
    label: str | None = None
    textstring: str | None = None
    num_cadast: str | None = None
    code_secti: str | None = None
    code_commu: str | None = None
