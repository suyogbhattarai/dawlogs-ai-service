from typing import Literal  # Restricts action names and effect slugs to allowed values.
from pydantic import BaseModel, Field  # Provides typed proposal models and validates their fields.


FxSlug = Literal["parametric_eq", "compressor", "reverb", "delay", "saturator"]  # Lists the supported effect slugs.


class AddFxProposal(BaseModel):  # Represents a proposal to add an effect; it does not apply the effect.
    action: Literal["ADD_FX"] = "ADD_FX"  # Identifies this proposal as an add-effect action.
    track_id: int = Field(gt=0)  # Requires a positive DAW track ID.
    fx_slug: FxSlug  # Requires an effect slug from the supported list.


class SetVolumeProposal(BaseModel):  # Represents a volume proposal; it does not change the DAW.
    action: Literal["SET_VOLUME"] = "SET_VOLUME"  # Identifies this proposal as a volume action.
    track_id: int = Field(gt=0)  # Requires a positive DAW track ID.
    level: int = Field(ge=0, le=100)  # Restricts volume to the 0–100 percentage range.