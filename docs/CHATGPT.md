# ChatGPT 独立分流

`dist/chatgpt.list` 将 ChatGPT、Codex 的 OpenAI 服务接口、登录、自有静态资源和 Sora 分到 `ChatGPT`，先于通用的 `AI-Services`。其他 AI 服务继续使用各自已有分组。

## 接入

在私人配置中创建 `ChatGPT` 选择组，加入自己的新加坡节点及需要的备用节点，再添加以下规则，放在外部广告规则之后、`ai.list` 之前：

```ini
RULE-SET,https://raw.githubusercontent.com/Accelerator586/surge-rules/main/dist/chatgpt.list,ChatGPT,no-resolve,update-interval=3600
```

订阅节点筛选、节点地址、订阅凭证和进程路径保留在私人配置中。ChatGPT 的选择与 Google、GitHub、通用 AI 分组相互独立。为兼容尚未订阅新列表的旧客户端，`ai.list` 中原有的 OpenAI 条目继续保留；已接入的客户端由更早的 `chatgpt.list` 命中。

## 范围与来源

- `chatgpt.com`、`openai.com`、`oaistatic.com`、`oaiusercontent.com`、`oaistatsig.com`、`cdn.openaimerge.com`：见 [OpenAI 官方网络建议](https://help.openai.com/en/articles/9247338-network-recommendations-for-chatgpt-errors-on-web-and-apps)。`openai.com` 包括 API、登录和开发控制台；`chatgpt.com` 包括 Codex 使用的 WebSocket。
- [chat.com](https://chat.com/) 跳转到 ChatGPT；[sora.com](https://sora.com/) 跳转到 `sora.chatgpt.com`。
- 不将共享的 Cloudflare、Azure、Auth0、Stripe、WorkOS 或 Google 登录平台的整个父域划入 ChatGPT。这些平台继续遵循已有规则；出现特定接口误拦截时，按维护约定审核精确例外。
- 不将上游通用 AI 列表中的所有条目复制进来，也不以域名含有 openai/chatgpt 关键词作为归属依据。

## SkyDive 和语音

域名列表不能捕获所有 IP 直连形式的实时流量。OpenAI 官方网络建议说明 ChatGPT Voice 优先使用 UDP 3478，TCP 443 可作为后备，并发布了持续更新的 [语音服务 IP 清单](https://openai.com/chatgpt-voice.json)。

Mac 可在私人配置中将实际 SkyDive 应用及其辅助进程指向 `ChatGPT`，使实时 IP 连接和控制接口跟随同一选择组。iPhone 配置不使用 Mac 进程规则；如需覆盖 IP 形式的语音连接，在私人配置中维护官方语音 IP 路由，并为所有 IP 规则设置 `no-resolve`。进程规则和 IP 段不发布到本仓库。

检查的是最终出口和实际会话质量：UDP 探测有回应、HTTP 可达或分流命中，只能证明对应检查通过，不能据此认定 SkyDive 的实时交互不再卡顿。统一出口也不是已经证实的 SkyDive 硬性要求。
