from langchain_core.tools import tool  # Marks this function as a tool the language model can call.
from dawlogs_ai_service.actions.formatters import add_fx_to_frontend_action_tag  # Imports the frontend-compatible proposal formatter.
from dawlogs_ai_service.actions.schemas import AddFxProposal, FxSlug  # Imports the validated proposal model and supported effect slugs.

@tool  # Makes this function available for a model to request through tool calling.
def propose_add_fx(track_id: int,fx_slug: FxSlug) -> str: #Defines the tool's validated arguments and its text result

    """Propose adding a supported effect to a DAW track; this does not apply the effect.

    Args:
        track_id: Positive ID of the track that should receive the effect.
        fx_slug: Supported effect slug, such as reverb or compressor.
    """  # Gives the model a description and parameter guidance for choosing this tool.
    proposal = AddFxProposal(track_id=track_id, fx_slug=fx_slug)  # Validates the requested track ID and effect slug.
    return add_fx_to_frontend_action_tag(proposal)  # Returns a proposal tag for later approval; it does not change the DAW.