conversation_context = {}

def get_context(conversation_id: str) -> int | None:
    """Return the last scheme ID stored for the conversation, or None."""
    return conversation_context.get(conversation_id)

def set_context(conversation_id: str, scheme_id: int) -> None:
    """Store the scheme ID as the current context for the conversation."""
    conversation_context[conversation_id] = scheme_id
