"""Shared model configuration helpers — read by all agents at startup."""

import os


def get_default_model(fallback: str = "gpt-5.2"):
    """Return the configured default model for standard agents."""
    model = os.getenv("DEFAULT_MODEL", fallback)
    return _resolve(model)


def is_openai_provider() -> bool:
    """Return True when the configured provider is OpenAI (not LiteLLM).

    OpenAI model IDs never contain a slash (e.g. 'gpt-5.2', 'o3').
    Any 'provider/model' string (e.g. 'anthropic/claude-sonnet-4-6',
    'litellm/gemini/gemini-3-flash') is treated as a LiteLLM-routed model.

    OpenCode Go is OpenAI-compatible, so it also returns True.
    """
    return "/" not in os.getenv("DEFAULT_MODEL", "")


def is_opencode_provider() -> bool:
    """Return True when OpenCode Go is configured as the provider."""
    return bool(os.getenv("OPENCODE_API_KEY"))


def get_opencode_base_url() -> str:
    """Return the OpenCode API base URL (defaults to opencode.ai)."""
    return os.getenv("OPENCODE_BASE_URL", "https://opencode.ai/zen/go/v1")


def _resolve(model: str):
    """Route 'provider/model' strings through LitellmModel.

    Handles both explicit 'litellm/<model>' and bare 'provider/model' forms.
    OpenAI model IDs contain no slash, so they pass through unchanged.

    When OpenCode Go is active, models pass through as-is (OpenCode is
    OpenAI-compatible, no LiteLLM wrapper needed).
    """
    if "/" not in model:
        return model
    bare = model[len("litellm/") :] if model.startswith("litellm/") else model
    try:
        from agency_swarm import LitellmModel  # noqa: PLC0415

        return LitellmModel(model=bare)
    except ImportError:
        return model
