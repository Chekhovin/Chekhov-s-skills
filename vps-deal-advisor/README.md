# VPS Deal Advisor Skill

一套跨 AI Agent 可复用的海外 VPS 调研、大促优惠采集、本机线路实测与选购决策 Skill。沉淀自多源实测与 2026 黑五全流程调研实战，不绑定特定年份、城市或单一主机商。

## 目录结构

```text
vps-deal-advisor/
├── SKILL.md                          # 核心工作流 SOP 与安全边界（按需渐进加载）
├── README.md                         # 本说明文件
├── agents/
│   └── openai.yaml                   # Codex / OpenAI 类 Agent 界面元数据
├── references/
│   ├── intel-sources.md              # 信息源地图、公开 API/TG 频道采集与防滞后策略
│   ├── network-and-pitfalls.md       # 中国三网/省网路由规律、用途分类、大促避坑与支付红线
│   └── report-template.md            # 终版购买建议报告输出模板
└── scripts/
    ├── fetch_tg_channel.py           # Telegram 公开频道（t.me/s/）翻页抓取与关键词过滤（零依赖）
    ├── query_pickmyvps.py            # 按「省份-运营商」提取 PickMyVPS 24h 延迟/回程/丢包（零依赖）
    └── direct_probe.py               # 本机直连测速复刻工具（仅进程内绕过代理变量，自动脱敏 IP）
```

## 如何在不同 AI Agent 中复用

- **Antigravity (AGY)**：将 `vps-deal-advisor/` 目录复制到项目的 `.agents/skills/vps-deal-advisor/` 或全局配置 `~/.gemini/config/skills/vps-deal-advisor/`。
- **Claude Code / Codex / OpenCode**：复制到对应 Agent 的 `skills/vps-deal-advisor/` 目录，或在提示词中引用 `SKILL.md`。
- **通用对话**：直接将 `SKILL.md` 作为系统/任务流程提示，按需附带 `references/` 文档与 `scripts/` 工具运行。

## 快速命令行用法（Python 3 标准库，零第三方依赖）

```bash
# 1. 抓取 Telegram 公开频道近 5 页黑五/优惠帖子
python3 scripts/fetch_tg_channel.py --channel lowendtalk_offer --pages 5 --keyword "黑五,Black Friday,CN2,9929"

# 2. 按指定「省份-运营商」查询 PickMyVPS 实测库（例如 江苏-电信、广东-联通、上海-移动）
python3 scripts/query_pickmyvps.py --probe "上海-电信" --region US --route CN2GIA --max-loss 1.0

# 3. 本机直连复刻测速（不动系统代理，支持传入自定义 JSON 节点列表）
python3 scripts/direct_probe.py --builtin --samples 5
```

## 安全与隐私承诺

- 全部脚本仅执行只读 HTTP(S) GET/HEAD 与 TCP 握手测速，绝不写入第三方接口。
- `direct_probe.py` 仅在当前 Python 进程内存中清除代理环境变量，绝不停止代理进程或修改系统网络配置，且输出默认脱敏本机 IPv4 后两段。
- 遇到 Cloudflare Turnstile / CAPTCHA 严格遵守不绕过原则。
