class NL2SQLError(Exception):
    """Base error for NL2SQL pipeline."""

class LLMResponseError(NL2SQLError):
    """LLM returned an unusable response."""

class SQLValidationError(NL2SQLError):
    """Generated SQL failed validation."""
