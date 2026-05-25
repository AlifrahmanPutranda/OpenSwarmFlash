from typing import Optional
from agency_swarm.tools import BaseTool
from pydantic import Field

from shared_tools.opencode_models import (
    OPCODE_GO_MODELS,
    fetch_opencode_models,
    format_model_list,
)


class ListModels(BaseTool):
    """
    Lists available OpenCode Go models.

    When OpenCode Go is configured as the provider, fetches the live model
    list from the API.  Falls back to the built-in static list if the API
    is unreachable.

    Use this tool when the user asks:
    - "What models are available?"
    - "Show me available models"
    - "List models"
    - "/models"
    """

    provider: Optional[str] = Field(
        None,
        description=(
            "Optional provider filter (e.g. 'DeepSeek', 'Alibaba', 'Zhipu AI'). "
            "Leave empty to list all models."
        ),
    )

    def run(self):
        import os

        api_key = os.getenv("OPENCODE_API_KEY")
        base_url = os.getenv("OPENCODE_BASE_URL")

        if api_key:
            models = fetch_opencode_models(api_key=api_key, base_url=base_url)
        else:
            models = OPCODE_GO_MODELS

        if self.provider:
            models = [m for m in models if m.provider.lower() == self.provider.lower()]
            if not models:
                return f"No models found for provider '{self.provider}'."

        result = format_model_list(models)
        result += (
            "\n\nTo switch models, ask the user to edit DEFAULT_MODEL in .env "
            "or run the onboarding wizard again."
        )
        return result
