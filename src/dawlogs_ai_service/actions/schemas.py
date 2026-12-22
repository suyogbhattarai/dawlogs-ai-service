from typing import Literal  # Restricts the action name to a known value.
from pydantic import BaseModel, Field  # Defines the proposal and validates its fields.

class SetVolumeProposal(BaseModel):  # Represents a proposed volume change, not an executed action.
        action: Literal["SET_VOLUME"] = "SET_VOLUME"  # Identifies this proposal as a track-volume change.    level: int = Field(ge=0, le=100)  # Limits the proposed volume to the DAW's 0–100 percentage range.
        track_id: int = Field(gt=0)  # Requires a positive track ID.
        level: int = Field(ge=0, le=100)  # Limits the proposed volume to the DAW's 0–100 percentage range.


