# VPS 调研信息源与采集实战手册

本文档总结海外 VPS 选购调研中实测高信噪比的公开信息源、数据结构、采集技巧与常见坑点。实际执行时应标注抓取日期（`as-of`），避免将过时数据当作当前在售状态。

## 1. 信息源分层地图

| 层级 | 典型站点 / 渠道 | 主要用途 | 推荐采集方式 |
| --- | --- | --- | --- |
| **方法论与商家档案** | `meowvps.com/blog/resrec/`、`meowvps.com/VPS/`、`meowvps.com/blog/` | 地区线路分级、商家信用/黑历史、晚高峰家宽单线程横评 | 静态/JSON 直抓（`/VPS/` 底层常有 `/vendors/index.json` + 单商家 JSON） |
| **多维度测评库** | `digvps.com`（`/review`、`/update-log`、`/insight`） | 商家评级、近期促销日志、停服/拔线公告核验 | SSR 页面直抓（Nuxt payload 或 HTML 解析） |
| **分省三网 24h 探针库** | `pickmyvps.com`（公开 `GET /api/dataset`） | **核心定量依据**：获取目标「省份-运营商」24h 中位延迟、真实回程、24h TCP/ICMP 丢包率 | 使用 [../scripts/query_pickmyvps.py](../scripts/query_pickmyvps.py)（优先 `curl` 拉取防部分 Python TLS 指纹 403） |
| **实时大促主战场** | LowEndTalk (`lowendtalk.com`) 黑五/网一主贴 + 闪购楼层 | 官方规则、闪购排期、大促宏观行情（如硬件涨价、循环 vs 非循环趋势） | 抓取主贴 `p1` 及最新 1–2 页；若中间页触发反爬验证，结合公开监控频道补齐，禁止绕过验证 |
| **实时补货与优惠推送** | Telegram 公开频道 `t.me/s/lowendtalk_offer`、`t.me/s/PMV_Stock`、`t.me/s/PoorVPSMsg` | 追踪最近 3–10 天全部黑五/补货机型、线路标签、有货时长（判断秒空还是现货） | 使用 [../scripts/fetch_tg_channel.py](../scripts/fetch_tg_channel.py)，通过 `?before=<min_msg_id>` 向前翻页 |
| **单商家促销监控** | `racknerd.plus` 等聚合页 | 查常驻 Special 套餐与下单 PID | **必须防滞后核验**：部分监控站走静态缓存（如 4h+ 缓存或滞后于当年黑五最新档），务必与官方/LET 实帖交叉核对 |
| **社区长文与一线避坑** | `idcflare.com`、NodeSeek、V2EX 等技术社区 | 抢鸡实战经验、一线支付风控/砍单/跑路实录 | 常见 Discourse 站若直抓遇 `Cf-Mitigated: challenge` (403)，禁止绕过；仅在用户授权且其可见浏览器已可直接访问时读取（如 `ego-browser` 同源 `fetch("/t/topic/<id>.json?print=true")`） |
| **本机实时延迟榜** | `findping.com` + 各厂商官方 Looking Glass (LG) | 验证用户**本机宽带**实际延迟，排查本机出口特殊路由 | 见下文第 3 节与 [../scripts/direct_probe.py](../scripts/direct_probe.py) |

## 2. 关键数据解析避坑（高频 Bug 预防）

1. **PickMyVPS `/api/dataset` 零值丢包陷阱**：
   - `data.loss24h[node_id].tcp_ping["<省份>-<运营商>"]` 为 `0` 代表 **0.00% 丢包（最优）**。
   - **切忌**在脚本中使用 `val or fallback` 取值，否则会把 `0` 当作 Falsy 吞掉误判为缺失！必须显式判断 `val is not None`。
   - `medians`、`loss24h`、`returnRoutes` 位于顶层 `data` 下按 `str(node["id"])` 索引，而非全部嵌套在 `node` 对象内部。
   - `medians` 往往细化到**具体省份-运营商**（如 `江苏-电信`、`浙江-电信`、`广东-移动`），务必优先取用户所在省份键，不要用上海/广州代替内陆省份。
2. **WAF / TLS 指纹差异**：
   - 部分站点（如 `pickmyvps.com`）用 Python `urllib` 请求可能返回 403，而标准 `curl -A "Mozilla/5.0 ..."` 正常 200；脚本内优先支持 `curl` 拉取，但**若出现 Cloudflare challenge (`Cf-Mitigated: challenge` / `Just a moment`)，立即停止，绝不绕过**。
3. **超长测速截图识别 SOP**：
   - 聊天工具常把超长竖图压缩到最长边 1024px（如 307×1024 塞下 50 行），直接整图阅读极易看错小数点与路线小字。
   - 正确做法：按每 10–12 行（含 15–25px 重叠防切断行）切分为 5–6 张子图，用 Lanczos 放大 4× 后分批读取并去重合并；任何粘连不清的字符标注 `[模糊]`，绝不臆造。
4. **Telegram 公开频道翻页**：
   - `https://t.me/s/<channel>` 默认返回最新 ~20 条，从 HTML 中提取最小消息编号 `min_id` 后访问 `https://t.me/s/<channel>?before=<min_id>` 即可无登录稳定回溯；一般翻 6–8 页（120–160 条）即可完整覆盖大促核心周期。

## 3. FindPing 与本机直连测速复刻要点

1. **浏览器代理出口污染**：
   - 浏览器打开 `findping.com` 时，先检查页面显示的「我的位置 / 出口 IP 归属」。若显示为海外代理节点（如美国/新加坡/香港节点），说明浏览器流量经过了代理，页面测出的不是用户本地宽带延迟。
2. **不改代理的直连探测判定**：
   - 若用户本机仅开启 HTTP/SOCKS 代理环境变量或浏览器规则分流（非全局 TUN 接管），在独立测速脚本子进程内清除 `HTTP_PROXY`/`HTTPS_PROXY`/`ALL_PROXY` 后请求 `https://api.findping.com/api/v1/network`（只读 GET），即可确认是否已直连用户真实宽带出口。
   - 若本机为全局 TUN 接管，则脚本同样会走代理；此时应如实告知用户，由用户自行决定是否临时在代理规则中放行测速目标，**Agent 严禁触碰代理进程或系统配置**。
3. **FindPing 测速算法对齐**：
   - FindPing 首页包含两类节点：官方公开 HTTPS Looking Glass 端点（可完全本地复刻）与平台私有探针（`/measure/v1/https`，需网页会话短期 `Bearer ticket`）。
   - 本地复刻采用一致算法：先发 1 次预热请求建立 TCP+TLS 连接，再在同一 Keep-Alive 连接上连续测 5 次 `HEAD` 请求取中位数作为 HTTPS RTT，并辅以 5 次独立 TCP 握手 RTT 与失败计数，结果与网页实测通常吻合在 1–5ms 内。
   - 严禁调用 FindPing 的 `/measurements/*/results` 回传接口污染其线上数据库。
