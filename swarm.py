import os
from dotenv import load_dotenv
from agents import set_tracing_disabled, set_tracing_export_api_key
from patches.patch_agency_swarm_dual_comms import apply_dual_comms_patch
from patches.patch_file_attachment_refs import apply_file_attachment_reference_patch
from patches.patch_ipython_interpreter_composio import (
    apply_ipython_composio_context_patch,
)
from patches.patch_utf8_file_reads import apply_utf8_file_read_patch

load_dotenv()

# ── OpenCode Go provider setup ────────────────────────────────────────────
# If OPENCODE_API_KEY is set, route all LLM calls through OpenCode's
# OpenAI-compatible endpoint. The original OPENAI_API_KEY (if any) is
# preserved for media-generation tools (image, video) that need direct
# OpenAI access.
if os.getenv("OPENCODE_API_KEY"):
    _direct_key = os.getenv("OPENAI_API_KEY")
    if _direct_key and _direct_key != os.getenv("OPENCODE_API_KEY"):
        os.environ["_DIRECT_OPENAI_API_KEY"] = _direct_key
    os.environ["OPENAI_API_KEY"] = os.getenv("OPENCODE_API_KEY", "")
    os.environ["OPENAI_BASE_URL"] = os.getenv(
        "OPENCODE_BASE_URL", "https://opencode.ai/zen/go/v1"
    )
    _diag_base = os.environ.get("OPENAI_BASE_URL", "(not set)")
    _diag_provider = "OpenCode"
else:
    _diag_base = (
        os.environ.get("OPENAI_BASE_URL") or "https://api.openai.com/v1 (default)"
    )
    _diag_provider = "OpenAI" if os.getenv("OPENAI_API_KEY") else "unknown (no key)"
if (
    not os.getenv("OPENCODE_API_KEY")
    and not os.getenv("OPENAI_API_KEY")
    and not os.getenv("ANTHROPIC_API_KEY")
    and not os.getenv("GOOGLE_API_KEY")
):
    print(
        "WARNING: No API key configured! Set OPENCODE_API_KEY or another provider in .env"
    )

apply_utf8_file_read_patch()
apply_dual_comms_patch()
apply_file_attachment_reference_patch()
apply_ipython_composio_context_patch()

# ── Patch: tell the AgentSwarm CLI to use our model, not "agency-swarm/default" ─
try:
    import agency_swarm.ui.demos.agentswarm_cli as _swarm_cli
    from config import get_agent_model as _get_agent_model

    _swarm_cli._MODEL = os.environ.get("DEFAULT_MODEL", "gpt-5.2")
except Exception:
    pass

# Tracing must always use a REAL OpenAI key — never send the OpenCode key
# to OpenAI's trace ingestion endpoint (which would reject it as invalid).
_tracing_key = os.getenv("_DIRECT_OPENAI_API_KEY")
if _tracing_key:
    set_tracing_export_api_key(_tracing_key)
else:
    set_tracing_disabled(True)


def create_agency(load_threads_callback=None):
    from agency_swarm import Agency
    from agency_swarm.tools import Handoff, SendMessage

    from orchestrator import create_orchestrator
    from virtual_assistant import create_virtual_assistant
    from deep_research import create_deep_research
    from data_analyst_agent import create_data_analyst
    from slides_agent import create_slides_agent
    from docs_agent import create_docs_agent
    from video_generation_agent import create_video_generation_agent
    from image_generation_agent import create_image_generation_agent

    orchestrator = create_orchestrator()
    virtual_assistant = create_virtual_assistant()
    deep_research = create_deep_research()
    data_analyst = create_data_analyst()
    slides_agent = create_slides_agent()
    docs_agent = create_docs_agent()
    video_generation_agent = create_video_generation_agent()
    image_generation_agent = create_image_generation_agent()

    all_agents = [
        orchestrator,
        virtual_assistant,
        slides_agent,
        deep_research,
        data_analyst,
        docs_agent,
        video_generation_agent,
        image_generation_agent,
    ]

    send_message_flows = [
        (orchestrator, specialist, SendMessage)
        for specialist in all_agents
        if specialist is not orchestrator
    ]

    handoff_flows = [
        (a > b, Handoff) for a in all_agents for b in all_agents if a is not b
    ]

    agency = Agency(
        *all_agents,
        communication_flows=send_message_flows + handoff_flows,
        name="OpenSwarm",
        shared_instructions="shared_instructions.md",
        load_threads_callback=load_threads_callback,
    )

    return agency


if __name__ == "__main__":
    agency = create_agency()
    agency.tui(show_reasoning=True, reload=False)
