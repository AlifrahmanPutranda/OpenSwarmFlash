"""OpenCode Go model discovery — fetch model list from API or use static fallback.

Models are tagged with capability flags so the system can automatically
route each agent to the best model for its task.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen


@dataclass
class OpenCodeModel:
    id: str
    name: str
    provider: str
    compatible: bool  # True = OpenAI-compatible, False = Anthropic-compatible
    capabilities: set[str] = field(default_factory=lambda: {"text"})

    @property
    def model_id(self) -> str:
        return self.id

    @property
    def is_multimodal(self) -> bool:
        """Whether this model supports vision/image inputs."""
        return "vision" in self.capabilities or "multimodal" in self.capabilities

    @property
    def is_fast(self) -> bool:
        """Whether this model is optimized for speed."""
        return "fast" in self.capabilities

    @property
    def is_reasoning(self) -> bool:
        """Whether this model has strong reasoning capabilities."""
        return "reasoning" in self.capabilities


# ── Static model registry ────────────────────────────────────────────────
# Capability tags:
#   text       — basic text chat completions (all models have this)
#   vision     — can process/understand images (multimodal input)
#   multimodal — full multimodal (vision + audio + other modalities)
#   reasoning  — strong chain-of-thought / deep reasoning
#   fast       — optimized for low-latency responses
#
# Sourced from: https://opencode.ai/docs/go/
OPCODE_GO_MODELS: list[OpenCodeModel] = [
    # ── Multimodal (vision-capable) ──
    OpenCodeModel("glm-5.1", "GLM-5.1", "Zhipu AI", True, {"text", "vision", "multimodal", "reasoning"}),
    OpenCodeModel("glm-5", "GLM-5", "Zhipu AI", True, {"text", "vision", "multimodal", "reasoning"}),
    OpenCodeModel("kimi-k2.6", "Kimi K2.6", "Moonshot AI", True, {"text", "vision", "multimodal", "reasoning"}),
    OpenCodeModel("kimi-k2.5", "Kimi K2.5", "Moonshot AI", True, {"text", "vision", "multimodal", "reasoning"}),
    OpenCodeModel("mimo-v2.5-pro", "MiMo-V2.5-Pro", "Moonshot AI", True, {"text", "vision", "multimodal", "reasoning"}),
    OpenCodeModel("mimo-v2.5", "MiMo-V2.5", "Moonshot AI", True, {"text", "vision", "multimodal", "reasoning"}),
    OpenCodeModel("qwen3.6-plus", "Qwen3.6 Plus", "Alibaba", True, {"text", "vision", "multimodal", "reasoning"}),
    OpenCodeModel("qwen3.5-plus", "Qwen3.5 Plus", "Alibaba", True, {"text", "vision", "multimodal", "reasoning"}),
    # ── Text-only (non-multimodal) strong reasoning ──
    OpenCodeModel("deepseek-v4-pro", "DeepSeek V4 Pro", "DeepSeek", True, {"text", "reasoning"}),
    OpenCodeModel("deepseek-v4-flash", "DeepSeek V4 Flash", "DeepSeek", True, {"text", "fast"}),
    # ── Anthropic-compatible (text-only, separate client) ──
    OpenCodeModel("minimax-m2.7", "MiniMax M2.7", "MiniMax", False, {"text"}),
    OpenCodeModel("minimax-m2.5", "MiniMax M2.5", "MiniMax", False, {"text"}),
]


# ── Capability-based model selection ──────────────────────────────────────


def get_models_by_capability(
    models: list[OpenCodeModel] | None = None,
    *,
    required_capabilities: set[str] | None = None,
) -> list[OpenCodeModel]:
    """Filter models that have ALL of the required capabilities."""
    if models is None:
        models = OPCODE_GO_MODELS
    if not required_capabilities:
        return list(models)
    return [m for m in models if required_capabilities.issubset(m.capabilities)]


def find_model(
    model_id: str,
    models: list[OpenCodeModel] | None = None,
) -> OpenCodeModel | None:
    """Find a model by its ID."""
    if models is None:
        models = OPCODE_GO_MODELS
    for m in models:
        if m.id == model_id:
            return m
    return None


def suggest_model_for_agent(
    agent_type: str,
    *,
    prefer_fast: bool = True,
) -> str | None:
    """Suggest the best OpenCode Go model for a given agent type.

    Agent types and their recommended models:
    - 'orchestrator':     fast text-only (deepseek-v4-flash)
    - 'general':          fast text-only (deepseek-v4-flash)
    - 'deep_research':    reasoning text-only (deepseek-v4-pro)
    - 'data_analyst':     fast text-only (deepseek-v4-flash)
    - 'docs':             fast text-only (deepseek-v4-flash)
    - 'slides':           multimodal (qwen3.6-plus) — needs vision
    - 'image_generation': multimodal (qwen3.6-plus) — needs vision
    - 'video_generation': multimodal (qwen3.6-plus) — needs vision

    Returns the model ID or None if no suitable model found.
    """
    agent_type = agent_type.lower().replace(" ", "_")

    # Agents that need multimodal/vision
    vision_agents = {"slides", "image_generation", "video_generation"}
    # Agents that need strong reasoning
    reasoning_agents = {"deep_research", "orchestrator", "data_analyst"}

    candidates = OPCODE_GO_MODELS

    if agent_type in vision_agents:
        candidates = get_models_by_capability(candidates, required_capabilities={"vision"})
        # Prefer qwen3.6-plus for vision tasks
        for m in candidates:
            if "qwen3.6-plus" in m.id:
                return m.id
        return candidates[0].id if candidates else None

    if agent_type in reasoning_agents and not prefer_fast:
        candidates = get_models_by_capability(candidates, required_capabilities={"reasoning"})
        # Exclude vision models for text-only tasks
        non_vision = [m for m in candidates if not m.is_multimodal]
        if non_vision:
            # Prefer deepseek-v4-pro
            for m in non_vision:
                if "deepseek-v4-pro" in m.id:
                    return m.id
            return non_vision[0].id
        return candidates[0].id if candidates else None

    # Default: fast text-only
    fast_models = [m for m in candidates if m.is_fast]
    if fast_models:
        return fast_models[0].id
    text_only = [m for m in candidates if not m.is_multimodal]
    return text_only[0].id if text_only else (candidates[0].id if candidates else None)


# ── API interaction ──────────────────────────────────────────────────────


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
                    capabilities={"text"},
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
    show_capabilities: bool = True,
) -> str:
    """Format model list as a human-readable string."""
    if models is None:
        models = OPCODE_GO_MODELS
    lines = ["Available OpenCode Go models:", ""]
    for m in models:
        tag = " [OK]" if m.compatible else " [ANTHROPIC]"
        caps = ""
        if show_capabilities and m.capabilities != {"text"}:
            caps = f"  [{', '.join(sorted(m.capabilities - {'text'}))}]"
        lines.append(f"  {m.id:24s}  {m.name:20s}  [{m.provider}]{tag}{caps}")
    lines.extend(
        [
            "",
            "Set DEFAULT_MODEL to the model ID (e.g. 'deepseek-v4-flash').",
            "Set AGENT_<NAME>_MODEL to override per agent (e.g. AGENT_SLIDES_MODEL=qwen3.6-plus).",
            "",
            "Capability tags: vision=can see/process images, multimodal=full multimodal input,",
            "reasoning=strong deep reasoning, fast=low-latency responses",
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
        if m.capabilities != {"text"}:
            caps = ", ".join(sorted(m.capabilities - {"text"}))
            label += f"  [{caps}]"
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
        caps = ""
        if m.capabilities != {"text"}:
            caps = f" [{', '.join(sorted(m.capabilities - {'text'}))}]"
        _console.print(
            f"  [cyan]{i}.[/cyan] {m.id:24s}  {m.name:20s}  [{m.provider}]{tag}{caps}"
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