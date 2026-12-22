from dawlogs_ai_service.actions.schemas import SetVolumeProposal  # Imports the validated volume-proposal model.

def to_frontend_action_tag(proposal: SetVolumeProposal) -> str:  # Converts a validated proposal into the current UI's action-tag format.
    return (  # Builds one tag that the existing frontend can recognize.
        f"@@ACTION:SET_VOLUME|trackId={proposal.track_id}"  # Includes the validated track ID.
        f"|level={proposal.level}@@"  # Includes the validated volume percentage and closes the tag.
    )  # Returns the completed action tag.