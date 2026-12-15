# GitHub 新加坡分流

`dist/github.list` 将 GitHub 网页、API、HTTPS／SSH Git、Git LFS、Raw、Release、Actions 产物、GHCR 和 Copilot 交给独立 `GitHub` 分组。本机可选择已有的新加坡出口：

```ini
[Proxy Group]
GitHub = select, SG-Direct, SG-Hy2

[Rule]
# 位于广告规则之后、通用 AI / Proxy / CN 之前。
RULE-SET,https://raw.githubusercontent.com/Accelerator586/surge-rules/main/dist/github.list,GitHub,no-resolve,update-interval=3600
```

## 覆盖及来源

63 条域名规则由 MIT 许可的 v2fly/domain-list-community 的 [GitHub](https://github.com/v2fly/domain-list-community/blob/master/data/github) 与 [GitHub Copilot](https://github.com/v2fly/domain-list-community/blob/master/data/github-copilot) 分类人工核对后转换。来源 blob 与修改方式记录在规则头和 NOTICE.md，许可证保留在 vendor/v2fly/LICENSE。

GitHub 自有域名使用后缀匹配，涵盖子域名和后续下载重定向；共享 S3、Azure Blob、WebPubSub 和 Arkose 主机只用精确 DOMAIN，不放行整个云平台。npmjs 子分类未纳入本次 GitHub 迁移，Homebrew 国内镜像继续交给 CN。

这是广告之后的普通服务分类。现有广告规则仍优先；没有为 GitHub 遥测新增广告例外。旧 proxy.list 中的 GitHub 项保留，供尚未新增 GitHub 分组的旧客户端使用。

## 本机优先级

若微信、小米互联、ToDesk 等已有整进程 CN 规则，其排除条件应覆盖 Google 和 GitHub 两份域名列表，使这两类服务继续执行后续广告及服务分类。Figma 的 Arkose 后缀规则也应排除精确的 `github-api.arkoselabs.com`，避免 GitHub 验证请求被提前归到 Figma。

域名分类不主动查询 DNS。HTTPS Git、SSH Git 使用可见 GitHub 主机名时都可命中；没有域名信息的 IP 连接仍遵守既有 IP／最终代理规则。已经建立的连接可能继续使用原出口，新的连接按新规则处理。

## 维护及验证

手动核对上游域名变化后编辑 rules/github.list，再运行构建、检查和测试；本文件不嵌套远程规则。核对 github.com、api.github.com、ssh.github.com、raw.githubusercontent.com、release-assets.githubusercontent.com、pkg-containers.githubusercontent.com、ghcr.io 及 Copilot 的实际出口，同时验证相似伪域名、共享云其他主机和中科大镜像的边界。

iPhone 需要先创建 GitHub 分组或重新导入更新后的本地配置；只刷新公共规则不会替手机创建策略组。
