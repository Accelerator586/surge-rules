# Surge rules

面向“已知 CN 服务独立分组、分类时不主动解析、未知流量走最终代理”的个人规则仓库。

本仓库负责规则分类。节点、密码、家庭网段、私人域名、端口转发和 Surge 功能设置保留在本机。

## 分流约定

| 文件 | Surge 分组 | 用途 |
| --- | --- | --- |
| `dist/cn-allow.list` | `CN` | 已确认的广告误拦截例外，放在外部广告规则前 |
| `dist/google-allow.list` | `Google` | 38 个已审核的 Google 控制台／API 精确例外，先于广告和旧 Developer 规则 |
| `dist/proxy-allow.list` | `Developer` | 开发控制台、登录及数据 API 的精确代理例外，放在外部广告规则前 |
| `dist/reject.list` | `REJECT` | 少量个人广告拦截补充 |
| `dist/google-ai.list` | `Google` | Gemini、NotebookLM、Antigravity 及 Gemini 开发服务的入口、静态资源和专用 API，先于通用 AI 分类 |
| `dist/google.list` | `Google` | Google 全家桶域名：Cloud、Payments、登录、Firebase、下载、Gmail、YouTube 等，放在广告之后、AI／Proxy／CN 之前 |
| `dist/github.list` | `GitHub` | GitHub 网页、Git、Raw、Release、Actions、GHCR 与 Copilot；位于广告之后、AI／Proxy／CN 之前 |
| `dist/chatgpt.list` | `ChatGPT` | ChatGPT、Codex 的 OpenAI 接口、静态资源及 Sora；位于广告之后、通用 AI 之前 |
| `dist/ai.list` | `AI-Services` | AI 服务及已有的 Discord / Midjourney 分类 |
| `dist/apple.list` | `Apple` | Apple 服务 |
| `dist/parsec.list` | `Parsec` | Parsec 服务 |
| `dist/encrypted-sni.list` | `EncryptedSNI` | encryptedsni.com |
| `dist/proxy.list` | `Proxy` | 通用代理例外，防止被后面的 CN 规则放行 |
| `dist/cn.list` | `CN` | 已知国内服务的域名与域名后缀 |

发布列表只包含 `DOMAIN` 和 `DOMAIN-SUFFIX`。不发布关键词、整进程直连、GEOIP、ASN、IP 地址段或嵌套远程订阅规则。除明确审核的 Google 自有品牌顶级域（如 `.google`、`.goog`）外，单标签顶级域、宽泛的 `com.cn` 等公共后缀以及部分共享云平台后缀也被排除。具体排除项见 `policy.json`。

这是偏保守的直连白名单。域名遗漏会走最终代理；它不承诺所有国内站点均直连，也不根据请求发生时的 IP 所在地推断服务归属。

## 在 Surge 中使用

1. 保留本机的 `[Proxy]` 和 `[Proxy Group]`，确认存在上表的分组。分组的直连/代理选择仍由本机控制。
2. 保留本机的局域网、回家网段和私人例外；IP 规则引用保持 `no-resolve`。
3. 将 `dist/surge-rules.conf` 中的规则加入现有 `[Rule]`。其中 `cn-allow.list`、`google-allow.list` 和 `proxy-allow.list` 必须放在所有外部广告规则之前，其他订阅放在外部广告规则之后。它是规则片段，不是完整配置，也不能作为模块导入。
4. 保留现有 Figma 专属规则，并放在通用代理/CN 规则之前。移除被替换的旧 CN/AI/Apple 订阅，以免旧的宽泛直连规则继续抢先命中。
5. `[Rule]` 只有一个最后的 `FINAL,Proxy,dns-failed`。使用规则模式。

`Developer` 默认跟随主线路，例如在 `[Proxy Group]` 中加入 `Developer = select, Master-Router`。旧配置如果仍将 `proxy-allow.list` 指向 Proxy，也能继续读取同一份域名列表；要独立切换开发者出口时，增加 Developer 分组并修改引用处的策略。

`Google` 统一选择新加坡出口，例如 `Google = select, SG-Hy2, SG-Direct`。`google-allow.list` 必须先于 `proxy-allow.list`，这样旧 Developer 精确规则不会抢走 Google 请求。`google-ai.list` 与 `google.list` 都指向 Google；旧的 Gemini／Google-Downloads 分组可改为 `select, Google`，以保留组名并统一出口。详见 [Google 分流说明](docs/GOOGLE.md)。

`GitHub` 独立选择新加坡出口，例如 `GitHub = select, SG-Direct, SG-Hy2`。接入范围、应用规则顺序和旧客户端兼容说明见 [GitHub 分流说明](docs/GITHUB.md)。

`ChatGPT` 独立选择出口，例如 `ChatGPT = select, SG-Hy2, SG-Direct`；本机也可以加入订阅中的新加坡及美国节点。`chatgpt.list` 必须先于 `ai.list`。SkyDive、语音的 IP 实时连接需要在私人配置中补充路由，详见 [ChatGPT 分流说明](docs/CHATGPT.md)。

订阅文件基址：

`https://raw.githubusercontent.com/Accelerator586/surge-rules/main/dist/`

示例：

```ini
RULE-SET,https://raw.githubusercontent.com/Accelerator586/surge-rules/main/dist/cn.list,CN,no-resolve,update-interval=3600
```

完整广告拦截并未包含在仅有少量补充的 `reject.list` 中。可继续单独订阅一套广告主规则，放在 `cn-allow.list` / `google-allow.list` / `proxy-allow.list` 之后、其他服务规则之前，并避免同时堆叠多套广告主规则。仅将已确认的误拦截域名放入前置例外，不要将整个 CN 集合或 Google 全部服务移到广告规则前。`google-allow.list` 和 `proxy-allow.list` 只接受精确的 DOMAIN 规则。仓库不启用 MITM，也不修改本机的解密设置。

`dist/validation.conf` 仅用于 Surge 语法检查。它将所有组指向 DIRECT，不能用作生产代理配置。

## DNS 边界

域名分类不做真实 DNS 查询。已选定 DIRECT 的请求仍须解析目标域名；代理节点自身也可能需要解析。这里不承诺所有应用、所有协议均零 DNS/IP 泄露。应用自行使用 DoH、增强模式的排除路由等问题，需要在本机单独审计。

## 编辑和验证

需要 Python 3.9+，无第三方依赖。

```sh
python3 scripts/rules.py build
python3 scripts/rules.py check
python3 -m unittest discover -s tests -v
python3 scripts/rules.py explain api2.cursor.sh
python3 scripts/rules.py explain unrelated-baidu-check.invalid
```

编辑 `rules/*.list`，不要手工编辑 `dist/`。规则文件不带策略名称，例如 `DOMAIN-SUFFIX,cursor.com`。`policy.json` 决定发布顺序、组名和排除项。

在装有 Surge 的 Mac 上再运行：

```sh
/Applications/Surge.app/Contents/Applications/surge-cli --check "$PWD/dist/validation.conf"
```

本地解释器只验证本仓库的域名分类；本机私人规则、外部广告规则和 Surge 功能开关仍须用 `surge-cli rule explain` 检查最终效果。

## 上游维护

- `vendor/sukka/` 保存 Sukka 原始快照，`vendor/v2fly/google.json` 保存递归 Google 子列表的原始文本；`sources.lock.json` 保存 SHA-256、来源和初始版本。
- `scripts/rules.py build` 完全离线，先验证原始文件哈希，再提取允许的域名类型、过滤、去重并生成发布文件。
- 每周一北京时间 06:17，GitHub Actions 尝试读取上游，运行检查，再创建或更新 `automation/upstream-update` 分支的 PR。有变化才提案，下载/校验失败则任务失败并保留 main 的旧版本。
- **不自动合并。** 更新报告完整列出新增和删除的规则。CN 新增条目扩大直连范围，须重点审阅。
- 定时工作流只更新 vendor、锁文件、dist 和更新报告，不修改构建代码和分流策略。
- GitHub Actions 若使用默认 GITHUB_TOKEN 创建 PR，GitHub 可能不会为该机器人 PR 再触发另一次 PR 检查；更新任务已在推送前执行同样的检查。仍应审阅差异；需要时可手工对该分支运行验证工作流。
- 仓库设置需允许 GitHub Actions 创建 PR；若被账号/组织策略禁止，工作流会明确失败，不回退为直接写 main。

手工检查上游：

```sh
python3 scripts/rules.py update
python3 scripts/rules.py check
python3 -m unittest discover -s tests -v
```

## 维护请求

ToDesk 安装器下载主机的 CN 规则，以及 Mac 整应用 CN 例外，见 [ToDesk 说明](docs/TODESK.md)。

Homebrew 使用中科大 API／Bottle 镜像时的本机配置和精确 CN 域名规则，见 [Homebrew 镜像说明](docs/HOMEBREW.md)。

Bilibili 视频分片重定向到外部 CDN 的补充规则及验证范围，见 [视频 CDN 说明](docs/BILIBILI.md)。

小米账号、互联和设备服务进入 CN。macOS“小米互联服务”的整个应用直连例外及其作用范围，见 [小米服务说明](docs/XIAOMI.md)。

微信主程序、内置网页、小程序和辅助进程整体通过 CN 的本机例外，见 [微信服务说明](docs/WECHAT.md)。

Firebase / Google Analytics、Google Play Console、Galaxy Store Seller Portal 的开发者规则、数据接口及验证范围，见 [开发者服务说明](docs/DEVELOPER.md)。Firebase 误拦截的背景见 [Firebase 控制台说明](docs/FIREBASE.md)。

Meta Muse 主站、Meta AI 与登录主机通过 AI-Services 分流；共享 Facebook 登录主机使用精确规则，见 [Muse 分流说明](docs/MUSE.md)。

可以在 GitHub 提交 Routing correction issue，也可以在 Codex 中说明“哪个公开域名应进入哪个组”。维护时补充规则和对应的回归案例，检查通过后提交 PR。

新增直连例外需要说明服务归属。不要为修复一个子域名而直接放行整个平台、共享云后缀或应用的全部进程流量。

## 来源与许可

Google 域名来自 MIT 许可的 [v2fly/domain-list-community](https://github.com/v2fly/domain-list-community/tree/master/data)。通用域名来源于 Sukka 及贡献者维护的 [SukkaW/Surge](https://github.com/SukkaW/Surge)，本仓库对数据进行了过滤和补充。许可及具体修改见 `LICENSE` 和 `NOTICE.md`。本项目不暗示上游作者认可个人分流策略。

手工运行上游更新工作流时，可将 `publish` 设为 `false`：仅下载并验证候选，不推送自动化分支或创建 PR。定时执行保持原有提案行为，仍不自动合并。
