from dawlogs_ai_service.actions.schemas import SetVolumeProposal, AddFxProposal  # Imports the validated volume-proposal model.

def to_frontend_action_tag(proposal: SetVolumeProposal) -> str:  # Converts a validated proposal into the current UI's action-tag format.
    return (  # Builds one tag that the existing frontend can recognize.
        f"@@ACTION:SET_VOLUME|trackId={proposal.track_id}"  # Includes the validated track ID.
        f"|level={proposal.level}@@"  # Includes the validated volume percentage and closes the tag.
    )  # Returns the completed action tag.

def add_fx_to_frontend_action_tag(proposal: AddFxProposal) -> str:  # Converts a validated FX proposal to the format the current frontend recognizes.
    return (  # Builds the complete proposal tag.
        f"@@ACTION:ADD_FX|trackId={proposal.track_id}"  # Includes the validated track ID.
        f"|fxSlug={proposal.fx_slug}@@"  # Includes the validated effect slug and closes the tag.
    )  # Returns the proposal tag without applying it.