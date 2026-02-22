"""Hit models using Pydantic V2 Discriminated Unions.

Each screening source is represented as a tagged union variant.
New sources should be added as a new model + variant in the Hit union.
"""
from typing import Annotated, Literal, Union

from pydantic import BaseModel, ConfigDict, Discriminator, Tag, TypeAdapter


class FircosoftDetails(BaseModel):
    """Detail payload for a Fircosoft screening hit."""

    model_config = ConfigDict(strict=True)

    list: str
    match_type: str
    ref_id: str


class PEPFetcherDetails(BaseModel):
    """Detail payload for a PEP Fetcher screening hit."""

    model_config = ConfigDict(strict=True)

    role: str
    country: str


class FircosoftHit(BaseModel):
    """A hit originating from the Fircosoft source."""

    model_config = ConfigDict(strict=True)

    source_type: Literal["Fircosoft"]
    details: FircosoftDetails


class PEPFetcherHit(BaseModel):
    """A hit originating from the PEP Fetcher source."""

    model_config = ConfigDict(strict=True)

    source_type: Literal["PEP_Fetcher"]
    details: PEPFetcherDetails


# TBD: Add additional hit source models here as new screening sources are integrated.

Hit = Annotated[
    Union[
        Annotated[FircosoftHit, Tag("Fircosoft")],
        Annotated[PEPFetcherHit, Tag("PEP_Fetcher")],
    ],
    Discriminator("source_type"),
]

hits_list_adapter: TypeAdapter[list[Hit]] = TypeAdapter(list[Hit])
