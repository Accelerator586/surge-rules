# ToDesk 下载和应用分流

官方 Mac 安装器可能从 `update.todesk.com` 下载完整安装包。挂载运行的安装器与 `/Applications/ToDesk.app` 是不同的进程路径，只有主应用路径的规则无法覆盖安装器。因此 `cn.list` 增加精确的 `DOMAIN,update.todesk.com`，使浏览器和安装器对该主机的下载使用 CN。

来源为 [ToDesk 官方下载中心](https://www.todesk.com/download.html) 与安装器的主机级连接记录。仅收录公开主机名，不发布个人设备信息、远程连接参数或完整私人配置。未将整个 todesk.com 或共享 CDN 后缀放行。

## Mac 整应用 CN

用户选择 ToDesk 整应用优先走 CN，包括安装器、主程序和独立后台服务。本机可在必要的 LAN／Home 规则之后、广告及一般服务分类之前添加：

```ini
PROCESS-NAME,ToDesk,CN
PROCESS-NAME,ToDesk_Installer,CN
PROCESS-NAME,/Volumes/ToDesk_Installer*/ToDesk_Installer.app/*,CN
PROCESS-NAME,/Applications/ToDesk.app/*,CN
PROCESS-NAME,ToDesk_Service,CN
PROCESS-NAME,todesk_service,CN
```

这项明确的应用级选择覆盖 ToDesk 访问的 Google／GitHub 域名；不要给这些 ToDesk 规则继续添加 Google／GitHub 排除条件。其他应用保留其原有服务分组和广告规则。公开生成列表仍只包含 DOMAIN／DOMAIN-SUFFIX，不包含进程规则。

iPhone 不使用这些 Mac 进程规则，只订阅公开域名分类。

## 已建立的下载连接

新规则影响新建连接，无法将已建立的 AWS TCP 下载无缝搬到直连。旧下载若仍使用原出口，需要由安装器重新发起请求；不要强制中断正在进行的远控会话。以连接记录核对实际出口，短时下载测速只代表采样时的表现。
