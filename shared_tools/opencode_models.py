"""OpenCode Go model discovery — fetch model list from API or use static fallback."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen


@dataclass
class OpenCodeModel:
    id: str
    name: str
    provider: str
    compatible: bool  # True = OpenAI-compatible, False = Anthropic-compatible

    @property
    def model_id(self) -> str:
        return self.id


# Static fallback list — used when the API is unreachable
# Sourced from: https://opencode.ai/docs/go/
OPCODE_GO_MODELS: list[OpenCodeModel] = [
    OpenCodeModel("glm-5.1", "GLM-5.1", "Zhipu AI", True),
    OpenCodeModel("glm-5", "GLM-5", "Zhipu AI", True),
    OpenCodeModel("kimi-k2.6", "Kimi K2.6", "Moonshot AI", True),
    OpenCodeModel("kimi-k2.5", "Kimi K2.5", "Moonshot AI", True),
    OpenCodeModel("mimo-v2.5-pro", "MiMo-V2.5-Pro", "Moonshot AI", True),
    OpenCodeModel("mimo-v2.5", "MiMo-V2.5", "Moonshot AI", True),
    OpenCodeModel("minimax-m2.7", "MiniMax M2.7", "MiniMax", False),
    OpenCodeModel("minimax-m2.5", "MiniMax M2.5", "MiniMax", False),
    OpenCodeModel("qwen3.6-plus", "Qwen3.6 Plus", "Alibaba", True),
    OpenCodeModel("qwen3.5-plus", "Qwen3.5 Plus", "Alibaba", True),
    OpenCodeModel("deepseek-v4-pro", "DeepSeek V4 Pro", "DeepSeek", True),
    OpenCodeModel("deepseek-v4-flash", "DeepSeek V4 Flash", "DeepSeek", True),
]


def get_default_base_url() -> str:
    return os.getenv("OPENCODE_BASE_URL", "https://opencode.ai/zen/go/v1")


def get_api_key() -> str | None:
    return os.getenv("OPENCODE_API_KEY") or None


def fetch_opencode_models(
    api_key: str | None = None,
    base_url: str | None = None,
    timeout: int = 10,
) -> list[OpenCodeModel]:
    """Fetch available models from the OpenCode Go API endpoint.

    Returns a list of OpenCodeModel instances. Falls back to the static list
    if the API is unreachable.
    """
    _url = (base_url or get_default_base_url()).rstrip("/") + "/models"
    _key = api_key or get_api_key()

    headers = {"Accept": "application/json"}
    if _key:
        headers["Authorization"] = f"Bearer {_key}"

    try:
        req = Request(_url, headers=headers, method="GET")
        with urlopen(req, timeout=timeout) as resp:
            data: dict[str, Any] = json.loads(resp.read().decode("utf-8"))
    except Exception:
        return list(OPCODE_GO_MODELS)

    raw = data.get("data") or data.get("models") or []
    if not isinstance(raw, list):
        return list(OPCODE_GO_MODELS)

    known = {m.id: m for m in OPCODE_GO_MODELS}
    result: list[OpenCodeModel] = []
    seen: set[str] = set()
    for entry in raw:
        mid = (entry.get("id") or "").strip()
        if not mid or mid in seen:
            continue
        seen.add(mid)
        if mid in known:
            result.append(known[mid])
        else:
            # Determine compatibility from known list or infer from name
            compatible = not any(
                kw in mid.lower() for kw in ("minimax", "claude", "anthropic")
            )
            result.append(
                OpenCodeModel(
                    id=mid,
                    name=entry.get("name") or _friendly_name(mid),
                    provider=entry.get("provider")
                    or entry.get("owned_by")
                    or "unknown",
                    compatible=compatible,
                )
            )

    if not result:
        return list(OPCODE_GO_MODELS)
    return result


def _friendly_name(model_id: str) -> str:
    """Convert a model ID to a friendly display name."""
    parts = model_id.replace("-", " ").replace("_", " ").split()
    return " ".join(p.capitalize() for p in parts)


def format_model_list(
    models: list[OpenCodeModel] | None = None,
    *,
    show_compatibility: bool = True,
) -> str:
    """Format model list as a human-readable string."""
    if models is None:
        models = OPCODE_GO_MODELS
    lines = ["Available OpenCode Go models:", ""]
    for m in models:
        tag = " [OK]" if m.compatible else " [ANTHROPIC]"
        lines.append(f"  {m.id:24s}  {m.name:20s}  [{m.provider}]{tag}")
    lines.extend(
        [
            "",
            "Set DEFAULT_MODEL to the model ID (e.g. 'deepseek-v4-flash').",
            "[OK] = OpenAI-compatible (works with current setup)",
            "[ANTHROPIC] = Anthropic-compatible (needs separate client config)",
        ]
    )
    return "\n".join(lines)


def select_model_interactive(
    models: list[OpenCodeModel] | None = None,
    *,
    prompt: str = "Select a model:",
) -> OpenCodeModel | None:
    """Run an interactive model selection prompt.

    Falls back to the static model list if none provided.
    Returns the selected model, or None if cancelled.
    """
    if models is None:
        models = OPCODE_GO_MODELS

    try:
        import questionary
        from questionary import Choice, Style as QStyle
    except ImportError:
        return _fallback_console_select(models, prompt)

    _style = QStyle(
        [
            ("qmark", "fg:#4fc3f7 bold"),
            ("question", "bold"),
            ("answer", "fg:#4fc3f7 bold"),
            ("pointer", "fg:#4fc3f7 bold noreverse"),
            ("highlighted", "noreverse"),
            ("selected", "fg:#4fc3f7 bold noreverse"),
            ("instruction", "fg:#555555 italic noreverse"),
        ]
    )

    choices = []
    for m in models:
        label = f"{m.name:22s}  ({m.provider})"
        if not m.compatible:
            label += "  ⚠"
        choices.append(Choice(title=label, value=m))

    selected = questionary.select(prompt, choices=choices, style=_style).ask()
    return selected  # type: ignore[return-value]


def _fallback_console_select(
    models: list[OpenCodeModel],
    prompt: str,
) -> OpenCodeModel | None:
    """Plain console fallback when questionary is unavailable."""
    from rich.console import Console

    _console = Console()
    _console.print(f"\n[bold]{prompt}[/bold]")
    for i, m in enumerate(models, 1):
        tag = "" if m.compatible else " (⚠ Anthropic)"
        _console.print(
            f"  [cyan]{i}.[/cyan] {m.id:24s}  {m.name:20s}  [{m.provider}]{tag}"
        )
    while True:
        raw = input("Enter number (or press Enter to skip): ").strip()
        if not raw:
            return None
        if raw.isdigit() and 1 <= int(raw) <= len(models):
            return models[int(raw) - 1]
        _console.print("[red]Invalid choice, try again.[/red]")


def save_model_selection(
    model: OpenCodeModel, env_path: str | Path | None = None
) -> None:
    """Save the selected model as DEFAULT_MODEL in .env."""
    from dotenv import set_key

    path = env_path or Path.cwd() / ".env"
    set_key(str(path), "DEFAULT_MODEL", model.id)
    print(f"  DEFAULT_MODEL set to '{model.id}' ({model.name})")
