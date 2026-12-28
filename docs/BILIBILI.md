# Bilibili 视频 CDN 重定向

主站和 `bilivideo.com` 入口直连，不代表实际视频分片也使用同一策略。播放器可通过 HTTP 302 跳到其他 CDN 主机，这些连接需要重新匹配规则。

## 已确认的补充

| 目标 | 规则 | 依据 |
| --- | --- | --- |
| `txl6.nexitech.cn` | 精确 DOMAIN | Chrome Network 面板显示 `upos-sz-mirrorhwo1.bilivideo.com` 的视频 `.m4s` 请求返回 302，跳到此主机。 |
| `edge.mountaintoys.cn` 及其子域名 | DOMAIN-SUFFIX | 同一播放器的视频分片错误记录包含此子域下的动态节点；实际连接确认多个节点使用该命名范围。 |

2026-12-08 对公开视频 `BV1rXkfzFE9K` 的 Chrome 播放故障进行检查：上述重定向目标未命中 CN，落入最终代理；部分视频分片收到 0 字节，播放器记录 `[Dash] Fragment Loaded Error`。将这些目标改走 CN 后，同一原标签页恢复播放，动态节点开始持续返回视频数据。

列表只补充已确认的精确主机和动态视频节点所在的 `edge` 子域，不放行整个 `nexitech.cn`、`mountaintoys.cn` 或所有 `.cn`。未确认的新 CDN 仍按最终代理处理。此规则用于视频下载，不是广告误拦截例外，不需要将广告或统计主机加入直连例外。

本仓库不保存完整视频请求 URL、签名参数、账号标识、浏览器会话或私人网络信息。规则依照实际公开服务请求分类，不表示这些 CDN 的所有权属于 Bilibili，也不保证未来 CDN 调度范围保持不变。

## Upstream boundary guard

The 2026-12-28 scheduled update proposed `DOMAIN-SUFFIX,nexitech.cn`, broadening the reviewed exact video-host allowance. Existing boundary tests correctly stopped publishing. `policy.json` now excludes the parent from imported CN rules while preserving the local exact `txl6.nexitech.cn` entry. A synthetic upstream regression test verifies both unrelated-host rejection and the positive video-host match. Other new upstream domains remain reviewable candidates; fixing this guard does not approve them.
