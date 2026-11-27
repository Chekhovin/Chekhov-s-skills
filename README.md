# Chekhov's Skills

简体中文 | [English](./README.en.md)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-zh-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/hero-zh-light.svg">
    <img src="./assets/hero-zh-dark.svg" width="100%" alt="Chekhov's Skills — 面向 AI Agent 的四大可复用技能与零依赖 Python 核验工作流">
  </picture>
</p>

一个面向 AI 编码代理与深度研究工作流的**证据优先型（Evidence-First）**技能仓库。

本仓库将可复用的 `SKILL.md` 操作规范、跨运行时提示词适配包（`AGENTS.md` / `CLAUDE.md` / `CONVENTIONS.md` / `PORTABLE_PROMPT.md`）、领域参考手册以及**零第三方依赖的 Python 自动化核验脚本**打包在一起。它不提供脆弱的一次性提示词，而是要求 Agent 在下结论前先跑通基线测试、建立材料台账或执行本机真实链路探测。

## 技能模块总览

| 技能模块 | 核心领域 | 核心机制与解决的问题 | 主要规范入口 | 随附脚本、模板与资产 |
| :--- | :--- | :--- | :--- | :--- |
| **[`api-quality-check`](./api-quality-check)** | 编码模型 API 质量与漂移核验 | 首 Token 能力冒烟测试（`max_tokens=1`）、`LT-lite` 对数概率追踪、`B3IT-lite` 边界输入漂移检测，支持 `OpenAI`、`OpenAI-Compatible` 与 `Anthropic` 协议 | [`SKILL.md`](./api-quality-check/SKILL.md)<br>[`workflows.md`](./api-quality-check/references/workflows.md)<br>[`endpoint-types-playbook.md`](./api-quality-check/references/endpoint-types-playbook.md) | [`api_quality_check.py`](./api-quality-check/scripts/api_quality_check.py)<br>[`run_batch_checks.sh`](./api-quality-check/scripts/run_batch_checks.sh)<br>[`run_daily_check.sh`](./api-quality-check/scripts/run_daily_check.sh) |
| **[`llm-benchmark-analyst`](./llm-benchmark-analyst)** | 大模型评测证据检索与分析 | 限定受控评测集范围，按 10 大能力维度路由，强制执行同代锚点对比、前代对比、多模态榜单提取与内联数据缺陷警告 | [`SKILL.md`](./llm-benchmark-analyst/SKILL.md)<br>[`AGENTS.md`](./llm-benchmark-analyst/AGENTS.md)<br>[`CLAUDE.md`](./llm-benchmark-analyst/CLAUDE.md)<br>[`PORTABLE_PROMPT.md`](./llm-benchmark-analyst/PORTABLE_PROMPT.md) | [`core-dimensions.md`](./llm-benchmark-analyst/references/core-dimensions.md)<br>[`benchmark-source.md`](./llm-benchmark-analyst/references/benchmark-source.md)<br>[`data-defect-warnings.md`](./llm-benchmark-analyst/references/data-defect-warnings.md)<br>[`report-template.md`](./llm-benchmark-analyst/references/report-template.md) |
| **[`hss-research-writing-skill-pack`](./hss-research-writing-skill-pack)** | 人文社科研究与学术论文工作台 | 文件化研究工作台（`材料台账` → `证据矩阵` → `论证地图` → `提纲与初稿` → `四轮证据/引用/结构/去 AI 腔审计`） | [`README.md`](./hss-research-writing-skill-pack/README.md)<br>[`core/.../SKILL.md`](./hss-research-writing-skill-pack/core/hss-research-writing/SKILL.md)<br>[`packages/codex/AGENTS.md`](./hss-research-writing-skill-pack/packages/codex/AGENTS.md)<br>[`packages/aider/CONVENTIONS.md`](./hss-research-writing-skill-pack/packages/aider/CONVENTIONS.md) | [`10 套学术 Markdown 模板`](./hss-research-writing-skill-pack/core/hss-research-writing/templates)<br>[`hss-research-writing.skill`](./hss-research-writing-skill-pack/dist/hss-research-writing.skill)<br>[`install.sh`](./hss-research-writing-skill-pack/scripts/install.sh) |
| **[`vps-deal-advisor`](./vps-deal-advisor)** | 海外 VPS 多源调研与线路实测 | 大促/补货情报采集、按「省份-运营商」提取 24h 回程路由与丢包率、不动系统代理的本机直连 HTTP/TCP 测速复刻 | [`SKILL.md`](./vps-deal-advisor/SKILL.md)<br>[`README.md`](./vps-deal-advisor/README.md)<br>[`network-and-pitfalls.md`](./vps-deal-advisor/references/network-and-pitfalls.md) | [`fetch_tg_channel.py`](./vps-deal-advisor/scripts/fetch_tg_channel.py)<br>[`query_pickmyvps.py`](./vps-deal-advisor/scripts/query_pickmyvps.py)<br>[`direct_probe.py`](./vps-deal-advisor/scripts/direct_probe.py) |

## 快速上手与可直接运行的命令

先克隆本仓库：

```bash
git clone https://github.com/Chekhovin/Chekhov-s-skills.git
cd Chekhov-s-skills
```

仓库内所有 Python 脚本均基于 **Python 3 标准库**（`urllib`、`ssl`、`socket`、`json`、`argparse`）编写，无需 `pip install` 任何第三方依赖即可直接运行。

---

### 1. `api-quality-check` — 编码模型 API 兼容性与模型漂移检测

验证目标 API 端点是否满足 coding CLI、终端 Agent 或 OpenClaw 工作流要求，并通过基线对账检测接口是否发生暗中量化、路由降级或输出漂移。

```bash
export APIQ="./api-quality-check/scripts/api_quality_check.py"

# 1. 运行能力冒烟测试（自动探查 max_tokens=1 首 Token 输出与 logprobs 支持度）
python3 "$APIQ" smoke \
  --provider "OpenAI-Compatible" \
  --base-url "https://example.com/v1/chat/completions" \
  --api-key "$API_KEY" \
  --model-id "example-coding-model" \
  --output ./smoke.json \
  --html-output ./smoke.html

# 2. 生成标准化、跨工具可复用的 provider.json 配置文件
python3 "$APIQ" init-config \
  --provider "OpenAI-Compatible" \
  --base-url "https://example.com/v1/chat/completions" \
  --api-key "$API_KEY" \
  --model-id "example-coding-model" \
  --name "prod-coding-endpoint" \
  --config-output ./provider.json

# 3. 采集 B3IT-lite 基线并在后续巡检中比对漂移
python3 "$APIQ" b3it-baseline --config ./provider.json --output ./b3it-baseline.json
python3 "$APIQ" b3it-detect --config ./provider.json --baseline ./b3it-baseline.json --html-output ./b3it-report.html
```

- **多端点批量与日常归档巡检**：使用 [`run_batch_checks.sh`](./api-quality-check/scripts/run_batch_checks.sh) 可一键对 `providers.json` 执行批量检测并生成带 `index.html` 的可视化报告目录；使用 [`run_daily_check.sh`](./api-quality-check/scripts/run_daily_check.sh) 可按日期归档单端点的日常漂移报告。
- **配套参考文档**：[`workflows.md`](./api-quality-check/references/workflows.md) · [`endpoint-types-playbook.md`](./api-quality-check/references/endpoint-types-playbook.md) · [`kimi-coding-quickstart.md`](./api-quality-check/references/kimi-coding-quickstart.md) · [`kimi-anthropic-quickstart.md`](./api-quality-check/references/kimi-anthropic-quickstart.md) · [`config-schema.md`](./api-quality-check/references/config-schema.md) · [`providers.example.json`](./api-quality-check/references/providers.example.json)。

---

### 2. `llm-benchmark-analyst` — 受控评测集下的大模型证据分析

防止模型分析报告流于“挑高分宣传”或编造分数。该工作流将评测范围严格锁定在受控评测集内，先按能力维度路由，再强制附上同代锚点对比、前代版本对比与评测集方法论缺陷警告。

- **按工具选择入口文件**：
  - Agent Skills 原生环境（Codex / OpenClaw / Antigravity）：[`llm-benchmark-analyst/SKILL.md`](./llm-benchmark-analyst/SKILL.md)
  - 读取 `AGENTS.md` 的编码代理：[`llm-benchmark-analyst/AGENTS.md`](./llm-benchmark-analyst/AGENTS.md)
  - Claude Code 环境：[`llm-benchmark-analyst/CLAUDE.md`](./llm-benchmark-analyst/CLAUDE.md)
  - Cursor / Windsurf / Cline / Roo / 网页对话直接粘贴：[`llm-benchmark-analyst/PORTABLE_PROMPT.md`](./llm-benchmark-analyst/PORTABLE_PROMPT.md)

加载后的典型触发提示词：

```text
仅在受控 benchmark 范围内分析 DeepSeek-V3.2 在代码与 Agentic Coding 维度的强项与短板，并与当前最新一代 Claude Opus、Claude Sonnet 和 GPT 锚点模型做同口径对比。
```

```text
检索当前多模态与 GUI/Computer-Use 领域的领先模型，用一句话说明每个 benchmark 实际测什么，并在正文中内联标注所有已知的数据缺陷警告。
```

- **配套参考文档**：[`core-dimensions.md`](./llm-benchmark-analyst/references/core-dimensions.md) · [`search-playbook.md`](./llm-benchmark-analyst/references/search-playbook.md) · [`data-defect-warnings.md`](./llm-benchmark-analyst/references/data-defect-warnings.md) · [`report-template.md`](./llm-benchmark-analyst/references/report-template.md) · [`benchmark-source.md`](./llm-benchmark-analyst/references/benchmark-source.md)。

---

### 3. `hss-research-writing-skill-pack` — 人文社科研究与学术写作工作台

专为历史学、社会学、政治学、法学、传播学、公共管理、教育学、哲学等定性/混合方法研究打造。它拒绝“一上来直接替你编造一篇论文”，而是把研究过程落地为可核查的 9 步本地文件工作台：

```text
research-workbench/
├── 00-task-brief.md          # 研究问题、时空与案例边界、核心贡献句
├── 10-source-ledger.md       # 一手档案、二手文献、访谈、政策与数据集总台账
├── 20-reading-memos/         # 单篇材料提炼卡片与文献矩阵条目
├── 30-coding/                # 质性访谈编码表、主题簇、政策/法律比较网格
├── 40-evidence-matrix.md     # 主张-证据映射表、反例清单与把握度评级
├── 50-argument-map.md        # 中心论点、分论点与可能反驳应对路径
├── 60-outline.md             # 章节级推进提纲
├── 70-draft.md               # 论文/综述/研究计划初稿
└── 80-revision-log.md        # 四轮审计记录（证据审计、引用审计、结构审计、去 AI 腔）
```

按常用 Agent 环境安装：

```bash
# Claude Code / Gemini CLI / Codex / Antigravity（直接复制主技能目录）
mkdir -p ~/.claude/skills
cp -R ./hss-research-writing-skill-pack/core/hss-research-writing ~/.claude/skills/

# 或在支持 .skill 归档包的 Gemini CLI 中直接安装
gemini skills install ./hss-research-writing-skill-pack/dist/hss-research-writing.skill

# 项目级 Codex 规范（复制 AGENTS.md + references + templates 到研究项目根目录）
cp -R ./hss-research-writing-skill-pack/packages/codex/* /path/to/research-project/

# 项目级 Aider 规范（复制 CONVENTIONS.md + references + templates 到研究项目根目录）
cp -R ./hss-research-writing-skill-pack/packages/aider/* /path/to/research-project/
```

- **核心规范与参考文档**：[`core/hss-research-writing/SKILL.md`](./hss-research-writing-skill-pack/core/hss-research-writing/SKILL.md) · [`workflow.md`](./hss-research-writing-skill-pack/core/hss-research-writing/references/workflow.md) · [`method-playbooks.md`](./hss-research-writing-skill-pack/core/hss-research-writing/references/method-playbooks.md) · [`citation-safety.md`](./hss-research-writing-skill-pack/core/hss-research-writing/references/citation-safety.md) · [`voice-and-polish.md`](./hss-research-writing-skill-pack/core/hss-research-writing/references/voice-and-polish.md) · [`ATTRIBUTION.md`](./hss-research-writing-skill-pack/ATTRIBUTION.md)。
- **10 套开箱即用模板**：[`source-ledger.md`](./hss-research-writing-skill-pack/core/hss-research-writing/templates/source-ledger.md)、[`literature-matrix.md`](./hss-research-writing-skill-pack/core/hss-research-writing/templates/literature-matrix.md)、[`archival-source-card.md`](./hss-research-writing-skill-pack/core/hss-research-writing/templates/archival-source-card.md)、[`qualitative-coding-sheet.md`](./hss-research-writing-skill-pack/core/hss-research-writing/templates/qualitative-coding-sheet.md)、[`policy-legal-comparison-grid.md`](./hss-research-writing-skill-pack/core/hss-research-writing/templates/policy-legal-comparison-grid.md)、[`evidence-matrix.md`](./hss-research-writing-skill-pack/core/hss-research-writing/templates/evidence-matrix.md)、[`argument-map.md`](./hss-research-writing-skill-pack/core/hss-research-writing/templates/argument-map.md)、[`section-outline.md`](./hss-research-writing-skill-pack/core/hss-research-writing/templates/section-outline.md)、[`revision-log.md`](./hss-research-writing-skill-pack/core/hss-research-writing/templates/revision-log.md)、[`reviewer-response.md`](./hss-research-writing-skill-pack/core/hss-research-writing/templates/reviewer-response.md)。

---

### 4. `vps-deal-advisor` — 海外 VPS 多源促销采集与本机直连线路核验

针对具体「省份 + 运营商」网络画像与核心用途（直连线路机 / 建站性能机 / 落地解锁机），交叉核验实时促销、24 小时回程路由（`CN2 GIA`、`9929`、`CMIN2`、`163`、`4837`、`CMI`）与跨网丢包率，并在不触碰系统代理服务的前提下从本机直连复刻测速。

```bash
# 1. 抓取 Telegram 公开频道（t.me/s/）近期黑五/闪购/补货贴并按关键词过滤
python3 ./vps-deal-advisor/scripts/fetch_tg_channel.py \
  --channel lowendtalk_offer \
  --pages 5 \
  --keyword "黑五,Black Friday,CN2,9929,CMIN2"

# 2. 按指定「省份-运营商」检索 PickMyVPS 24h 中位延迟、真实回程与 TCP 丢包率
python3 ./vps-deal-advisor/scripts/query_pickmyvps.py \
  --probe "上海-电信" \
  --region US \
  --route CN2GIA \
  --max-loss 1.0

# 3. 本机直连复刻 FindPing / Looking Glass 测速（仅进程内清空代理环境变量，自动脱敏本机 IPv4）
python3 ./vps-deal-advisor/scripts/direct_probe.py --builtin --samples 5
```

- **配套参考文档**：[`intel-sources.md`](./vps-deal-advisor/references/intel-sources.md) · [`network-and-pitfalls.md`](./vps-deal-advisor/references/network-and-pitfalls.md) · [`report-template.md`](./vps-deal-advisor/references/report-template.md)。

---

## 跨 Agent 运行时安装速查

| 目标 Agent 环境 | 推荐加载路径 / 接入方式 | 安装命令示例 |
| :--- | :--- | :--- |
| **Codex / OpenAI Agent Skills** | `$CODEX_HOME/skills/<skill-name>`（默认 `~/.codex/skills/`）或项目 `.agents/skills/` | `cp -R ./api-quality-check "${CODEX_HOME:-$HOME/.codex}/skills/"` |
| **Claude Code** | `~/.claude/skills/<skill-name>` 或项目 `.claude/skills/` | `cp -R ./vps-deal-advisor ~/.claude/skills/` |
| **Antigravity (AGY) / Gemini CLI** | `~/.gemini/config/skills/`、`~/.gemini/skills/` 或项目 `.agents/skills/` | `cp -R ./llm-benchmark-analyst ~/.gemini/skills/` |
| **Aider** | 项目根目录 `CONVENTIONS.md`（通过 `aider --read CONVENTIONS.md` 加载） | `cp -R ./hss-research-writing-skill-pack/packages/aider/* /path/to/project/` |
| **Cursor / Windsurf / Cline / 网页对话** | 将 `PORTABLE_PROMPT.md` 或 `SKILL.md` 直接粘贴至项目规则或系统提示词 | 参见 [`llm-benchmark-analyst/PORTABLE_PROMPT.md`](./llm-benchmark-analyst/PORTABLE_PROMPT.md) |

## 仓库目录结构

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

## 安全、隐私与使用边界

- **证据与引用红线**：严禁编造评测分数、文献页码、档案卷宗号或往年 VPS 促销价格；凡未经当次检索或原件核实的字段均强制标注 `[待核]` 或 `NOT_PROVEN`。
- **网络与代理只读安全**：`vps-deal-advisor` 与 `api-quality-check` 中的所有脚本仅执行只读探测与本地文件落盘。`direct_probe.py` 仅在当前 Python 进程内存中临时清除代理环境变量，绝不停止、重启或修改任何系统代理服务与网卡路由，且输出默认将本机 IPv4 后两段脱敏为 `x.y.*.*`。
- **反爬与人机验证合规**：遇到 Cloudflare Turnstile、CAPTCHA 或登录墙时立即停止并如实报告，严禁通过自动化脚本或无头浏览器绕过人机验证。
- **许可与署名说明**：仓库根目录暂未设统一 `LICENSE` 文件；如需二次分发，请先查阅 [`hss-research-writing-skill-pack/ATTRIBUTION.md`](./hss-research-writing-skill-pack/ATTRIBUTION.md) 中的上游项目致谢与设计说明。
