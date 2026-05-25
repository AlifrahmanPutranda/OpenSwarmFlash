"""Shared model configuration helpers — read by all agents at startup.

Supports per-agent model routing with capability-aware model selection.
When OpenCode Go is active, automatically selects the best model for each
agent based on capability requirements (text-only vs multimodal/vision).
"""

import os


# ── Model capability registry ────────────────────────────────────────────
# Maps model IDs to their capability sets.
# Models NOT listed here default to {"text"} (text-only / non-multimodal).
MODEL_CAPABILITIES: dict[str, set[str]] = {
    # Multimodal / Vision-capable models
    "qwen3.6-plus": {"text", "vision", "multimodal", "reasoning"},
    "qwen3.5-plus": {"text", "vision", "multimodal", "reasoning"},
    "glm-5.1": {"text", "vision", "multimodal", "reasoning"},
    "glm-5": {"text", "vision", "multimodal", "reasoning"},
    "kimi-k2.6": {"text", "vision", "multimodal", "reasoning"},
    "kimi-k2.5": {"text", "vision", "multimodal", "reasoning"},
    "mimo-v2.5-pro": {"text", "vision", "multimodal", "reasoning"},
    "mimo-v2.5": {"text", "vision", "multimodal", "reasoning"},
    # Text-only (non-multimodal) but strong reasoning
    "deepseek-v4-pro": {"text", "reasoning"},
    "deepseek-v4-flash": {"text", "fast"},
    # Anthropic-compatible (text-only via separate client)
    "minimax-m2.7": {"text"},
    "minimax-m2.5": {"text"},
}


def get_model_capabilities(model_id: str) -> set[str]:
    """Return capability tags for a model. Defaults to {'text'} if unknown."""
    return MODEL_CAPABILITIES.get(model_id, {"text"})


def has_capability(model_id: str, capability: str) -> bool:
    """Check if a model supports a specific capability."""
    return capability in get_model_capabilities(model_id)


def find_best_model_for_capability(
    required: set[str],
    fallback: str | None = None,
) -> str:
    """Find a model that supports ALL required capabilities.

    Searches MODEL_CAPABILITIES for a model whose capability set contains
    all required capabilities. Returns the first match (preferring models
    with 'fast' tag for non-reasoning tasks). Falls back to DEFAULT_MODEL
    or the fallback parameter.
    """
    candidates = []
    for model_id, caps in MODEL_CAPABILITIES.items():
        if required.issubset(caps):
            candidates.append(model_id)

    if not candidates:
        return fallback or get_default_model("qwen3.6-plus")

    # Prefer 'fast' models for simple tasks, otherwise pick first
    fast_ones = [m for m in candidates if "fast" in MODEL_CAPABILITIES.get(m, set())]
    if required <= {"text"} and fast_ones:
        return fast_ones[0]
    return candidates[0]


def get_default_model(fallback: str = "gpt-5.2"):
    """Return the configured default model for standard agents."""
    model = os.getenv("DEFAULT_MODEL", fallback)
    return _resolve(model)


def get_agent_model(agent_name: str) -> str:
    """Get the model for a specific agent, with fallback to DEFAULT_MODEL.

    Resolution order:
    1. AGENT_<UPPER_SNAKE_NAME>_MODEL env var (explicit per-agent override)
    2. DEFAULT_MODEL env var
    3. fallback to 'gpt-5.2'
    """
    env_var = f"AGENT_{agent_name.upper().replace('-', '_').replace(' ', '_')}_MODEL"
    model = os.getenv(env_var) or os.getenv("DEFAULT_MODEL", "")
    if model:
        return _resolve(model)
    return _resolve("gpt-5.2")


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
    bare = model[len("litellm/"):] if model.startswith("litellm/") else model
    try:
        from agency_swarm import LitellmModel  # noqa: PLC0415
        return LitellmModel(model=bare)
    except ImportError:
        return model