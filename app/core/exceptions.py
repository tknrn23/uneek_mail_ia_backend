class LLMConfigurationError(Exception):
    """Raised when the configured LLM provider cannot be used (missing/invalid config)."""

    pass