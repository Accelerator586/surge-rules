# Google 统一分流

Google 的页面、登录、静态资源、消息接口、Cloud／Payments、Firebase、Google Play、Gmail、YouTube、Android／Flutter／Dart 下载统一交给 `Google` 分组。当前部署选择新加坡出口；公共仓库只保存域名分类，不保存节点或账号信息。

## 来源与更新

采用 [v2fly/domain-list-community 的 Google 分类](https://github.com/v2fly/domain-list-community/blob/master/data/google)，递归解析 Android、Firebase、Flutter、YouTube 等 19 份原始子列表，保留 1,131 条 DOMAIN／DOMAIN-SUFFIX。`vendor/v2fly/google.json` 保存原文，锁文件记录 SHA-256，MIT 许可保存在相邻 LICENSE。`scripts/rules.py update` 与已有 Sukka 源一起更新，仍先生成可审核的提案。

普通域名转换为 DOMAIN-SUFFIX，`full:` 转为 DOMAIN；两个正则条目跳过。`@cn` 仅是上游属性，不代表本配置直连。`.google`、`.goog` 等 Google 品牌顶级域通过固定白名单审核；不允许把 `.app`、`.dev` 等公共注册域整体代理分类为 Google。没有引入 Google ASN、IP 段、关键词或 DNS 触发规则。

## 顺序

1. 本机必要的局域网／Home 规则。
2. `google-allow.list → Google`：38 个已有证据的精确控制台／API 例外，先于旧 Developer 规则及广告。
3. 其他已审核的 CN／Developer 例外；已有广告主规则及 `reject.list`。
4. `google-ai.list → Google`、`google.list → Google`，先于通用 AI／Proxy／CN 分类。
5. 其他服务分类，最后仍为 `FINAL,Proxy,dns-failed`。

`proxy-allow.list` 保留旧 Google 条目以兼容旧客户端；新配置中 google-allow 更早匹配，使这些请求使用 Google。三星 Seller Portal 仍使用 Developer。

```ini
[Proxy Group]
Google = select, SG-Hy2, SG-Direct
Gemini = select, Google
Google-Downloads = select, Google
```

以上节点名仅为本机已有节点的示例。旧 Gemini／Google-Downloads 分组可以保留别名，避免旧入口或应用单独回到 AWS。新增分组后应同步配置 iPhone；公共规则更新不能替手机修改本地分组。

若本机有微信、小米互联、ToDesk 的进程 CN 例外，需要给它们增加 `NOT RULE-SET google.list` 条件，使其中的 Google 请求仍进入 Google 分流及广告检查。其他应用请求继续 CN。本机 Dart 的 `www.google-analytics.com` 例外保持“指定 Dart 进程＋精确主机”，策略改为 Google；不会为其他进程整体放开统计域名。

普通 Google 广告／统计主机仍服从广告规则；不能将整个 google.list 移到广告之前。分类仅查看域名，不主动解析。未知域名及未匹配公网 IP 仍走最终代理；该设计无法凭空识别没有域名信息的 Google IP 连接。

## 验证边界

检查 Google 首页、Cloud Console、Payments、Firebase 数据 API、Gemini 消息 API、NotebookLM、Antigravity、Stitch、Maven 下载及 YouTube，确认规则和最终出口一致；同时检查三星、CN、未知域名及广告对照。HTTP 公共入口可达不等于账号权限、付款验证或地区资格已通过，账单操作仍由用户自行完成。
