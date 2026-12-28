# Bilibili 视频 CDN 重定向

主站和 `bilivideo.com` 入口直连，不代表实际视频分片也使用同一策略。播放器可通过 HTTP 302 跳到其他 CDN 主机，这些连接需要重新匹配规则。

## 已确认的补充

| 目标 | 规则 | 依据 |
| --- | --- | --- |
| `nexitech.cn` 及其子域名 | DOMAIN-SUFFIX | Chrome Network 面板显示 `upos-sz-mirrorhwo1.bilivideo.com` 的视频 `.m4s` 请求返回 302，跳到 `txl6.nexitech.cn`；2026-12-28 经维护者审核接受上游整域 CN 分类。 |
| `edge.mountaintoys.cn` 及其子域名 | DOMAIN-SUFFIX | 同一播放器的视频分片错误记录包含此子域下的动态节点；实际连接确认多个节点使用该命名范围。 |

2026-12-08 对公开视频 `BV1rXkfzFE9K` 的 Chrome 播放故障进行检查：上述重定向目标未命中 CN，落入最终代理；部分视频分片收到 0 字节，播放器记录 `[Dash] Fragment Loaded Error`。将这些目标改走 CN 后，同一原标签页恢复播放，动态节点开始持续返回视频数据。

当前范围包括已审核的 `nexitech.cn` 整域，以及动态视频节点所在的 `edge.mountaintoys.cn` 子域；不放行整个 `mountaintoys.cn` 或所有 `.cn`。未确认的新 CDN 仍按最终代理处理。此规则用于视频下载，不是广告误拦截例外，不需要将广告或统计主机加入直连例外。

本仓库不保存完整视频请求 URL、签名参数、账号标识、浏览器会话或私人网络信息。规则依照实际公开服务请求分类，不表示这些 CDN 的所有权属于 Bilibili，也不保证未来 CDN 调度范围保持不变。

## 整域分类审核

2026-12-28 的上游更新新增 `DOMAIN-SUFFIX,nexitech.cn`，最初与只允许 `txl6.nexitech.cn` 的旧测试预期冲突。维护者复核后明确接受整个 `nexitech.cn` 走 CN，因此移除先前单独添加的该 CN 来源排除，并以本地 `DOMAIN-SUFFIX,nexitech.cn` 替换冗余的精确规则。后续上游同步可正常导入相同父域，不再把旧测试预期当作永久排除理由。

测试覆盖根域、原视频主机和其他子域进入 CN；`nexitech.cn.attacker.invalid`、`notnexitech.cn`、其他未审核的 `mountaintoys.cn` 子域仍走最终代理。此次仅调整经明确审核的域，不批准其他上游候选，也不改变广告优先级或私人配置。
