# Chekhov's Skills

English | [简体中文](./README.zh-CN.md)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg">
    <img src="./assets/hero-dark.svg" width="100%" alt="Chekhov's Skills — Four portable AI agent skills and zero-dependency Python verification workflows">
  </picture>
</p>

An evidence-first repository of reusable `SKILL.md` specifications, multi-runtime prompt adapters, reference playbooks, and zero-dependency Python verification scripts for AI coding agents and research workflows.

Instead of fragile one-off prompts, each module packages a complete operating contract—enforcing baseline checks, source ledgers, or live network probes before an agent draws conclusions.

## Module Catalog

| Module | Domain | Mechanism & Core Capabilities | Primary Entrypoints | Bundled Scripts & Assets |
| :--- | :--- | :--- | :--- | :--- |
| **[`api-quality-check`](./api-quality-check)** | Coding-Model API Verification | First-token smoke tests (`max_tokens=1`), `LT-lite` logprob tracking, and `B3IT-lite` border-input drift detection across `OpenAI`, `OpenAI-Compatible`, and `Anthropic` protocols | [`SKILL.md`](./api-quality-check/SKILL.md)<br>[`workflows.md`](./api-quality-check/references/workflows.md)<br>[`endpoint-types-playbook.md`](./api-quality-check/references/endpoint-types-playbook.md) | [`api_quality_check.py`](./api-quality-check/scripts/api_quality_check.py)<br>[`run_batch_checks.sh`](./api-quality-check/scripts/run_batch_checks.sh)<br>[`run_daily_check.sh`](./api-quality-check/scripts/run_daily_check.sh) |
| **[`llm-benchmark-analyst`](./llm-benchmark-analyst)** | LLM Evaluation & Synthesis | Fixed-universe benchmark routing across 10 core capability dimensions, anchor/predecessor comparisons, multimodal leaderboard extraction, and inline defect warnings | [`SKILL.md`](./llm-benchmark-analyst/SKILL.md)<br>[`AGENTS.md`](./llm-benchmark-analyst/AGENTS.md)<br>[`CLAUDE.md`](./llm-benchmark-analyst/CLAUDE.md)<br>[`PORTABLE_PROMPT.md`](./llm-benchmark-analyst/PORTABLE_PROMPT.md) | [`core-dimensions.md`](./llm-benchmark-analyst/references/core-dimensions.md)<br>[`benchmark-source.md`](./llm-benchmark-analyst/references/benchmark-source.md)<br>[`data-defect-warnings.md`](./llm-benchmark-analyst/references/data-defect-warnings.md)<br>[`report-template.md`](./llm-benchmark-analyst/references/report-template.md) |
| **[`hss-research-writing-skill-pack`](./hss-research-writing-skill-pack)** | Humanities & Social Sciences Writing | File-backed academic research workbench (`source-ledger` → `evidence-matrix` → `argument-map` → `draft` → 4-pass citation & de-AI audit) | [`README.md`](./hss-research-writing-skill-pack/README.md)<br>[`core/.../SKILL.md`](./hss-research-writing-skill-pack/core/hss-research-writing/SKILL.md)<br>[`packages/codex/AGENTS.md`](./hss-research-writing-skill-pack/packages/codex/AGENTS.md)<br>[`packages/aider/CONVENTIONS.md`](./hss-research-writing-skill-pack/packages/aider/CONVENTIONS.md) | [`10 Markdown templates`](./hss-research-writing-skill-pack/core/hss-research-writing/templates)<br>[`hss-research-writing.skill`](./hss-research-writing-skill-pack/dist/hss-research-writing.skill)<br>[`install.sh`](./hss-research-writing-skill-pack/scripts/install.sh) |
| **[`vps-deal-advisor`](./vps-deal-advisor)** | Overseas VPS & Route Intelligence | Multi-source promotion scraping, province-ISP 24h return-route & packet-loss verification, and proxy-safe local TCP/HTTP direct latency probing | [`SKILL.md`](./vps-deal-advisor/SKILL.md)<br>[`README.md`](./vps-deal-advisor/README.md)<br>[`network-and-pitfalls.md`](./vps-deal-advisor/references/network-and-pitfalls.md) | [`fetch_tg_channel.py`](./vps-deal-advisor/scripts/fetch_tg_channel.py)<br>[`query_pickmyvps.py`](./vps-deal-advisor/scripts/query_pickmyvps.py)<br>[`direct_probe.py`](./vps-deal-advisor/scripts/direct_probe.py) |

## Quick Start & Runnable Workflows

Clone the repository once:

```bash
git clone https://github.com/Chekhovin/Chekhov-s-skills.git
cd Chekhov-s-skills
```

All bundled Python scripts run on **Python 3 standard library only** (`urllib`, `ssl`, `socket`, `json`, `argparse`) with zero `pip install` requirements.

---

### 1. `api-quality-check` — Verify Coding-Model APIs & Detect Drift

Evaluate whether a model endpoint is suitable for coding CLIs, terminal agents, or OpenClaw workflows, and check whether an endpoint has silently drifted from its baseline.

```bash
export APIQ="./api-quality-check/scripts/api_quality_check.py"

# 1. Run a capability smoke test (checks max_tokens=1 output & logprobs availability)
python3 "$APIQ" smoke \
  --provider "OpenAI-Compatible" \
  --base-url "https://example.com/v1/chat/completions" \
  --api-key "$API_KEY" \
  --model-id "example-coding-model" \
  --output ./smoke.json \
  --html-output ./smoke.html

# 2. Generate a normalized provider.json config
python3 "$APIQ" init-config \
  --provider "OpenAI-Compatible" \
  --base-url "https://example.com/v1/chat/completions" \
  --api-key "$API_KEY" \
  --model-id "example-coding-model" \
  --name "prod-coding-endpoint" \
  --config-output ./provider.json

# 3. Record a B3IT-lite baseline and detect drift later
python3 "$APIQ" b3it-baseline --config ./provider.json --output ./b3it-baseline.json
python3 "$APIQ" b3it-detect --config ./provider.json --baseline ./b3it-baseline.json --html-output ./b3it-report.html
```

- **Batch & daily automation**: Use [`run_batch_checks.sh`](./api-quality-check/scripts/run_batch_checks.sh) to evaluate a multi-endpoint `providers.json` and generate an `index.html` dashboard, or [`run_daily_check.sh`](./api-quality-check/scripts/run_daily_check.sh) for date-archived daily monitoring.
- **References**: [`workflows.md`](./api-quality-check/references/workflows.md) · [`endpoint-types-playbook.md`](./api-quality-check/references/endpoint-types-playbook.md) · [`kimi-coding-quickstart.md`](./api-quality-check/references/kimi-coding-quickstart.md) · [`kimi-anthropic-quickstart.md`](./api-quality-check/references/kimi-anthropic-quickstart.md) · [`config-schema.md`](./api-quality-check/references/config-schema.md) · [`providers.example.json`](./api-quality-check/references/providers.example.json).

---

### 2. `llm-benchmark-analyst` — Evidence-Bound Model Evaluation

Synthesize LLM benchmark performance without cherry-picking or score fabrication. The workflow locks retrieval to an approved benchmark universe and attaches methodology caveats inline.

- **Choose your runtime entrypoint**:
  - Agent Skills runtimes (Codex / OpenClaw / Antigravity): [`llm-benchmark-analyst/SKILL.md`](./llm-benchmark-analyst/SKILL.md)
  - Generic `AGENTS.md` coding agents: [`llm-benchmark-analyst/AGENTS.md`](./llm-benchmark-analyst/AGENTS.md)
  - Claude Code workflows: [`llm-benchmark-analyst/CLAUDE.md`](./llm-benchmark-analyst/CLAUDE.md)
  - Cursor / Windsurf / Cline / Roo / chat paste: [`llm-benchmark-analyst/PORTABLE_PROMPT.md`](./llm-benchmark-analyst/PORTABLE_PROMPT.md)

Example prompts once loaded:

```text
Analyze DeepSeek-V3.2's coding and agentic coding strengths and weaknesses using only the approved benchmark universe, and compare it against the latest Claude Opus, Claude Sonnet, and GPT anchor models.
```

```text
Find the current domain leaders in multimodal and GUI/computer-use benchmarks, explain what each benchmark tests in one clause, and include all inline data-defect warnings.
```

- **References**: [`core-dimensions.md`](./llm-benchmark-analyst/references/core-dimensions.md) · [`search-playbook.md`](./llm-benchmark-analyst/references/search-playbook.md) · [`data-defect-warnings.md`](./llm-benchmark-analyst/references/data-defect-warnings.md) · [`report-template.md`](./llm-benchmark-analyst/references/report-template.md) · [`benchmark-source.md`](./llm-benchmark-analyst/references/benchmark-source.md).

---

### 3. `hss-research-writing-skill-pack` — Ledger-First Academic Workbench

Designed for Humanities and Social Sciences (history, sociology, political science, law, communication, public policy, philosophy, and qualitative/mixed-methods research). It prevents AI hallucination by requiring a structured file workbench before drafting prose:

```text
research-workbench/
├── 00-task-brief.md          # Research question, scope, case unit, contribution claim
├── 10-source-ledger.md       # Master inventory of primary/secondary/archival/interview sources
├── 20-reading-memos/         # Per-source extraction memos & literature matrix rows
├── 30-coding/                # Qualitative coding sheets, themes, policy comparison grids
├── 40-evidence-matrix.md     # Claim-to-evidence mapping, counterexamples, confidence level
├── 50-argument-map.md        # Core thesis, sub-claims, and rebuttal paths
├── 60-outline.md             # Section-by-section analytical structure
├── 70-draft.md               # Manuscript draft
└── 80-revision-log.md        # 4-pass audit log (evidence, citation, structure, de-AI polish)
```

Install into your preferred agent environment:

```bash
# Claude Code / Gemini CLI / Codex / Antigravity (.agents/skills or user skill dir)
mkdir -p ~/.claude/skills
cp -R ./hss-research-writing-skill-pack/core/hss-research-writing ~/.claude/skills/

# Or install the pre-packaged .skill bundle in Gemini CLI
gemini skills install ./hss-research-writing-skill-pack/dist/hss-research-writing.skill

# Project-level Codex (AGENTS.md + references + templates)
cp -R ./hss-research-writing-skill-pack/packages/codex/* /path/to/research-project/

# Project-level Aider (CONVENTIONS.md + references + templates)
cp -R ./hss-research-writing-skill-pack/packages/aider/* /path/to/research-project/
```

- **Core files & references**: [`core/hss-research-writing/SKILL.md`](./hss-research-writing-skill-pack/core/hss-research-writing/SKILL.md) · [`workflow.md`](./hss-research-writing-skill-pack/core/hss-research-writing/references/workflow.md) · [`method-playbooks.md`](./hss-research-writing-skill-pack/core/hss-research-writing/references/method-playbooks.md) · [`citation-safety.md`](./hss-research-writing-skill-pack/core/hss-research-writing/references/citation-safety.md) · [`voice-and-polish.md`](./hss-research-writing-skill-pack/core/hss-research-writing/references/voice-and-polish.md) · [`ATTRIBUTION.md`](./hss-research-writing-skill-pack/ATTRIBUTION.md).
- **10 ready-to-use templates**: [`source-ledger.md`](./hss-research-writing-skill-pack/core/hss-research-writing/templates/source-ledger.md), [`literature-matrix.md`](./hss-research-writing-skill-pack/core/hss-research-writing/templates/literature-matrix.md), [`archival-source-card.md`](./hss-research-writing-skill-pack/core/hss-research-writing/templates/archival-source-card.md), [`qualitative-coding-sheet.md`](./hss-research-writing-skill-pack/core/hss-research-writing/templates/qualitative-coding-sheet.md), [`policy-legal-comparison-grid.md`](./hss-research-writing-skill-pack/core/hss-research-writing/templates/policy-legal-comparison-grid.md), [`evidence-matrix.md`](./hss-research-writing-skill-pack/core/hss-research-writing/templates/evidence-matrix.md), [`argument-map.md`](./hss-research-writing-skill-pack/core/hss-research-writing/templates/argument-map.md), [`section-outline.md`](./hss-research-writing-skill-pack/core/hss-research-writing/templates/section-outline.md), [`revision-log.md`](./hss-research-writing-skill-pack/core/hss-research-writing/templates/revision-log.md), [`reviewer-response.md`](./hss-research-writing-skill-pack/core/hss-research-writing/templates/reviewer-response.md).

---

### 4. `vps-deal-advisor` — Multi-Source VPS Deal & Route Verification

Triangulate overseas VPS promotions against real return-route quality (`CN2 GIA`, `CUII 9929`, `CMIN2`, `163`, `4837`, `CMI`) for a specific province and ISP, and run non-intrusive local latency probes.

```bash
# 1. Scrape recent promotions & restock alerts from public Telegram channels (t.me/s/)
python3 ./vps-deal-advisor/scripts/fetch_tg_channel.py \
  --channel lowendtalk_offer \
  --pages 5 \
  --keyword "Black Friday,CN2,9929,CMIN2"

# 2. Query PickMyVPS 24h median latency, return route, and TCP packet loss by Province-ISP
python3 ./vps-deal-advisor/scripts/query_pickmyvps.py \
  --probe "上海-电信" \
  --region US \
  --route CN2GIA \
  --max-loss 1.0

# 3. Replicate FindPing / Looking Glass direct HTTP & TCP RTT tests locally
#    (Clears proxy env vars in-process only; never modifies system proxy; masks local IPv4)
python3 ./vps-deal-advisor/scripts/direct_probe.py --builtin --samples 5
```

- **References**: [`intel-sources.md`](./vps-deal-advisor/references/intel-sources.md) · [`network-and-pitfalls.md`](./vps-deal-advisor/references/network-and-pitfalls.md) · [`report-template.md`](./vps-deal-advisor/references/report-template.md).

---

## Installing Into Your Agent Runtime

| Agent Runtime | Recommended Target Directory / Mechanism | Copy Command Example |
| :--- | :--- | :--- |
| **Codex / OpenAI Agent Skills** | `$CODEX_HOME/skills/<skill-name>` (default `~/.codex/skills/`) or `.agents/skills/` | `cp -R ./api-quality-check "${CODEX_HOME:-$HOME/.codex}/skills/"` |
| **Claude Code** | `~/.claude/skills/<skill-name>` or project `.claude/skills/` | `cp -R ./vps-deal-advisor ~/.claude/skills/` |
| **Antigravity (AGY) / Gemini CLI** | `~/.gemini/config/skills/` or `~/.gemini/skills/` or `.agents/skills/` | `cp -R ./llm-benchmark-analyst ~/.gemini/skills/` |
| **Aider** | Project-root `CONVENTIONS.md` (`aider --read CONVENTIONS.md`) | `cp -R ./hss-research-writing-skill-pack/packages/aider/* /path/to/project/` |
| **Cursor / Windsurf / Cline / Chat** | Paste `PORTABLE_PROMPT.md` or `SKILL.md` directly into project rules | See [`llm-benchmark-analyst/PORTABLE_PROMPT.md`](./llm-benchmark-analyst/PORTABLE_PROMPT.md) |

## Repository Structure

```text
Chekhov-s-skills/
├── assets/
│   ├── hero-dark.svg
│   ├── hero-light.svg
│   ├── hero-zh-dark.svg
│   └── hero-zh-light.svg
├── api-quality-check/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   ├── references/
│   └── scripts/
├── hss-research-writing-skill-pack/
│   ├── README.md
│   ├── ATTRIBUTION.md
│   ├── core/hss-research-writing/
│   │   ├── SKILL.md
│   │   ├── references/
│   │   └── templates/
│   ├── dist/hss-research-writing.skill
│   ├── packages/{codex,aider}/
│   └── scripts/install.sh
├── llm-benchmark-analyst/
│   ├── SKILL.md
│   ├── README.md
│   ├── AGENTS.md
│   ├── CLAUDE.md
│   ├── PORTABLE_PROMPT.md
│   ├── agents/openai.yaml
│   └── references/
└── vps-deal-advisor/
    ├── SKILL.md
    ├── README.md
    ├── agents/openai.yaml
    ├── references/
    └── scripts/
```

## Guardrails & Caveats

- **Evidence Integrity**: Never fabricate benchmark scores, citation page numbers, archival box IDs, or historical VPS promotion prices. Unverified fields are explicitly flagged (`[待核]` / `NOT_PROVEN`).
- **Network & Proxy Safety**: All diagnostic scripts in `vps-deal-advisor` and `api-quality-check` perform read-only probes or file-based evaluations. `direct_probe.py` unsets proxy environment variables strictly inside its own Python process memory, never stops or modifies system proxy daemons or network adapters, and masks local IPv4 addresses to `x.y.*.*` by default.
- **Anti-Bot Compliance**: Workflows strictly prohibit bypassing Cloudflare Turnstile, CAPTCHA, or authentication walls via automated scripts or headless browsers.
- **License Note**: A root `LICENSE` file has not been added yet; check [`hss-research-writing-skill-pack/ATTRIBUTION.md`](./hss-research-writing-skill-pack/ATTRIBUTION.md) for upstream design acknowledgments before redistributing.
