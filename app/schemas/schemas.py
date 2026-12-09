"""Pydantic request and response models for Patterns and DMC Floss."""

from typing import Annotated, List
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

TrimmedTitle = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)
]
TrimmedDesigner = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)
]
TrimmedDmcCode = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=40)
]
TrimmedColorName = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)
]


# --- PATTERN SCHEMAS ---
class PatternBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: TrimmedTitle = Field(
        ...,
        description="The name of the cross-stitch pattern design.",
        examples=["Starry Night"],
    )
    designer: TrimmedDesigner = Field(
        ...,
        description="The artist or brand who published the chart.",
        examples=["Dimensions"],
    )
    fabric_count: int = Field(
        ...,
        gt=0,
        description="Recommended Aida or Linen canvas weave thread count.",
        examples=[14],
    )
    grid_width: int = Field(
        ...,
        gt=0,
        description="Total stitch width count across the horizontal grid.",
        examples=[150],
    )
    grid_height: int = Field(
        ...,
        gt=0,
        description="Total stitch height count down the vertical grid.",
        examples=[200],
    )
    colors: List[str] = Field(
        default=[],
        max_length=20,
        description="List of pattern thread colors up to a maximum of 20 items.",
    )


class PatternCreate(PatternBase):
    pass


class PatternUpdate(PatternBase):
    pass


class PatternResponse(PatternBase):
    id: int = Field(..., description="Application-assigned internal pattern identifier.")


class ShoppingListItem(BaseModel):
    dmc_code: str
    thread_left: int


class ShoppingListResponse(BaseModel):
    pattern_id: int
    title: str
    ready_to_stitch: bool
    already_have: List[ShoppingListItem]
    need_to_buy: List[str]


# --- FLOSS SCHEMAS ---
class FlossBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dmc_code: TrimmedDmcCode = Field(
        ...,
        description="DMC thread color code.",
        examples=["DMC 310"],
    )
    color_name: TrimmedColorName = Field(
        ...,
        description="Human-readable thread color name.",
        examples=["Black"],
    )
    thread_owned: int = Field(
        ...,
        ge=0,
        description="Number of full or leftover thread currently in stash.",
        examples=[2],
    )


class FlossCreate(FlossBase):
    pass


class FlossUpdate(FlossBase):
    pass


class FlossResponse(FlossBase):
    id: int = Field(..., description="Application-assigned internal floss identifier.")
