<div align="center">

# 🚀 OpenSwarmFlash

![OpenSwarm](assets/new-framework.jpg)

</div>

**Advanced fork of OpenSwarm — with OpenCode Go support, dynamic model selection, and more.**

Create polished slide decks, research reports, data visualizations, documents, images, and videos — all from a single prompt in your terminal. No platform, no UI, no setup hassles.

✨ **One prompt → Complete deliverables**<br>
🎯 **8 specialized agents working together**<br>
⚡ **Install in 30 seconds, running in 60**<br>
🔧 **OpenCode Go subscription support** — 12+ models, one API<br>
🔧 **100% customizable and forkable**<br>

Based on [OpenSwarm](https://github.com/VRSEN/OpenSwarm) · Built on [Agency Swarm](https://github.com/VRSEN/agency-swarm)<br>

---

> 💼 **Investor or looking to integrate AI agents into your SaaS?**
> We're the team behind OpenSwarm and Agency Swarm, building the future of multi-agent systems.
> **[Partner with us →](https://vrsen-ai.notion.site/fee2d391a8d74b24baa04a0b648af83c?pvs=105)**

---

## 💡 What Makes This Different?

Instead of one agent trying to do everything poorly, you get **specialists coordinated by an orchestrator**.

### 🎯 Real Examples

Paste these into your terminal and watch magic happen:

- **"Create a complete investor pitch for OpenSwarm"** → Full deck + executive summary + market research
- **"Research my top 5 competitors and write 3 SEO-optimized blog posts"** → Competitive analysis + keyword research + publish-ready content
- **"Analyze this data and create a quarterly report with charts"** → Data insights + visualizations + formatted document
- **"Generate a product launch video with animations"** → Professional video with graphics and transitions
- **"Build me a marketing campaign for Q2"** → Strategy doc + creative assets + implementation timeline

Connect to 10,000+ external services (Gmail, Slack, GitHub, HubSpot) via Composio for even more power.

---

## 🤖 Meet Your AI Team

| Agent                      | What it does                                                                                                                                                                                 |
| -------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Orchestrator**           | Routes every user request to the right specialist(s). Never answers directly — pure coordination. Also handles `/models` to list available models.                                            |
| **Virtual Assistant**      | Handles everyday tasks: writing, scheduling, messaging, task management. Gains 10,000+ external integrations via [Composio](https://composio.dev) (Gmail, Slack, GitHub, HubSpot, and more). |
| **Deep Research**          | Conducts comprehensive, evidence-based web research with citations and balanced analysis.                                                                                                    |
| **Data Analyst**           | Analyses structured data, builds charts, runs statistical models — all inside an isolated IPython kernel.                                                                                    |
| **Slides Agent**           | Generates complete, visually polished HTML slide decks, then exports them to PPTX.                                                                                                           |
| **Docs Agent**             | Creates formatted Word documents and PDFs from outlines or raw content.                                                                                                                      |
| **Image Generation Agent** | Generates and edits images using Gemini 2.5 Flash Image / Gemini 3 Pro Image and fal.ai.                                                                                                     |
| **Video Generation Agent** | Produces videos via Sora (OpenAI), Veo (Google), and Seedance (fal.ai); also edits and combines clips.                                                                                       |

---

## 📦 Get Started in 30 Seconds

**For most users (recommended):**

```bash
npm install -g @vrsen/openswarm
openswarm
```

That's it! The setup wizard handles everything: authentication, dependencies, and configuration.

**Requirements:** Node.js 20+ (Python 3.10+ auto-installed)

## 🔧 Build Your Own Swarm

Fork this repo and create your own specialized AI team in minutes:

```bash
git clone https://github.com/AlifrahmanPutranda/OpenSwarmFlash.git
cd OpenSwarmFlash
```

Then tell **Claude Code**, **Cursor**, or **Codex**:

> _"Turn this into an SEO optimization swarm"_

They'll automatically customize all agents for your use case.

**Popular custom swarms:**

- **SEO Swarm:** Keyword research + competitor analysis + blog writing
- **Sales Swarm:** Lead research + outreach + proposal generation
- **Marketing Swarm:** Campaign planning + creative assets + analytics
- **Product Swarm:** Market research + feature specs + launch materials

## ⚙️ API Keys & Setup

The setup wizard walks you through everything, but you'll need at least one of these:

**Required (choose one):**

| Provider | Env Variable | Default Model |
|---|---|---|
| OpenAI | `OPENAI_API_KEY` | `gpt-5.2` |
| Anthropic | `ANTHROPIC_API_KEY` | `claude-sonnet-4-6` (via LiteLLM) |
| Google Gemini | `GOOGLE_API_KEY` | `gemini-3-flash` (via LiteLLM) |
| **OpenCode Go** | `OPENCODE_API_KEY` | Interactive `/models` picker |

**OpenCode Go** is a low-cost subscription ($5 first month, then $10/month) that gives you access to 12+ open-source coding models through a single API. Models include DeepSeek V4 Pro/Flash, Qwen3.5/3.6 Plus, Kimi K2.5/K2.6, GLM-5/5.1, MiMo-V2.5 (Pro), and MiniMax M2.5/M2.7.

```bash
# .env
OPENCODE_API_KEY=op-...
OPENCODE_BASE_URL=https://opencode.ai/zen/go/v1
DEFAULT_MODEL=deepseek-v4-flash
```

When using OpenCode Go, run `/models` in the TUI or select a model during setup to see the full list and pick your preferred model.

**Optional superpowers:**

- `COMPOSIO_API_KEY` - Unlock 10,000+ integrations (Gmail, Slack, GitHub, etc.)
- `GOOGLE_API_KEY` - Gemini image generation + Veo video
- `FAL_KEY` - Advanced video editing and effects
- `SEARCH_API_KEY` - Web search for research agent

Tools gracefully degrade when keys are missing — you'll get clear instructions on what to add.

---

## 🚀 Coming Soon

- **Agent Builder Agent** - Create custom swarms from a single prompt
- **OpenClaw + Claude Code integration** - All agents in one place

⭐ **Star us on GitHub** to stay updated and help us prioritize features!

## 🏗️ For Developers

**Local development:**

```bash
git clone https://github.com/VRSEN/openswarm.git
cd openswarm
python swarm.py
```

**Docker deployment:**

```bash
git clone https://github.com/VRSEN/openswarm.git
cd openswarm
cp .env.example .env        # Add your API keys
docker-compose up --build
```

**API server:**

```bash
python server.py           # Runs on localhost:8080
```

---

## 📺 Learn More

- **Watch the full demo:** [YouTube video →](https://youtu.be/c5DdXzqaeVU?si=rM2CNaZ8qVwMvqmz)
- **Multi-agent framework:** [Agency Swarm](https://github.com/VRSEN/agency-swarm)
- **Terminal UI for Agency Swarm:** [AgentSwarm](https://github.com/VRSEN/agentswarm-cli) (OpenCode-based TUI)
- **External integrations:** [Composio](https://composio.dev)
- **OpenCode Go docs:** [opencode.ai/docs/go/](https://opencode.ai/docs/go/)

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=VRSEN/OpenSwarm&type=date&legend=top-left)](https://www.star-history.com/#VRSEN/OpenSwarm&type=date&legend=top-left)

---

## 🔗 About This Fork

**OpenSwarmFlash** is a fork of [OpenSwarm](https://github.com/VRSEN/OpenSwarm) with enhancements and new features:

- 🚀 **OpenCode Go subscription support** — Use 12+ open-source models (DeepSeek, Qwen, Kimi, GLM, MiMo, MiniMax) through a single low-cost API
- 🎯 **Dynamic model selection** — Interactive `/models` picker during setup and in the TUI
- 🔧 **Additional provider flexibility** — Works alongside or as a replacement for OpenAI/Anthropic/Google

**Maintainer:** [@AlifrahmanPutranda](https://github.com/AlifrahmanPutranda/OpenSwarmFlash)

Original OpenSwarm was built by:
- **Artemii Shatokhin** ([GitHub](https://github.com/ArtemShatokhin))
- **Nick Bobrowski** ([GitHub](https://github.com/nicko-ai))

Built on [Agency Swarm](https://github.com/VRSEN/agency-swarm) — the multi-agent framework powering AI swarms.

---

## 📄 License

MIT — see [LICENSE](LICENSE).
