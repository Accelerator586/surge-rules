# Firebase / Google Analytics 控制台

外部广告规则中的 `DOMAIN-KEYWORD,analytics.` 会匹配 `analytics.google.com` 和 `firebaseanalytics.googleapis.com`。如果广告规则位于普通 Google 代理规则之前，浏览器可能显示连接意外关闭；请求被 Surge 拒绝时并没有到达 Google。

`rules/google-allow.list` 为 Google 控制台和开发 API 维护精确的 DOMAIN 例外，使用 Google 分组统一走新加坡。名单已扩展到 Firebase 数据接口、Google Play 和 Samsung Seller Portal，来源见 `developer-sources.json`。生成订阅必须位于所有外部广告规则之前，并携带 no-resolve。不要将整个 google.com 或 googleapis.com 后缀提前放行。

这里的开发控制台/API 例外不包含 `www.google-analytics.com`、`googlesyndication.com`、`googleadservices.com` 等通用采集或广告域名，也不放行 Firebase 其他应用的遥测域名。

例如：

```ini
RULE-SET,https://raw.githubusercontent.com/Accelerator586/surge-rules/main/dist/google-allow.list,Google,no-resolve,update-interval=3600
```

验证应包含控制台精确域名经 Proxy 转发、广告域名仍被拒绝、相似但无关域名不获得例外，以及不带登录凭据的 HTTPS 请求能完成 TLS / 跳转。未登录请求的成功不能证明具体项目权限或登录会话正常。

## Crashlytics 统计与问题列表

控制台的无崩溃用户／会话比例、趋势及问题列表可能调用 `crashlytics-pa.clients6.google.com` 和 `firebasecrashlytics.clients6.google.com`。接入时 Chrome 对这两个主机的连接被外部 Advertising.list 拒绝，而其他 Firebase 查询主机正常代理。将两者加入 google-allow 的精确 DOMAIN 例外，并保留 legacy proxy-allow 兼容项；默认规则顺序使其先于广告并进入 Google。

这项修复不把整个 Crashlytics／Firebase 后缀移到广告之前；SDK 采集、日志上报和普通广告域名继续使用原有规则。运行审计只记录公开主机名，不包含项目、用户或崩溃内容。
