# Homebrew 国内镜像

采用中科大提供的 [Homebrew Bottles 与 JSON API 镜像](https://mirrors.ustc.edu.cn/help/homebrew-bottles.html)。`rules/cn.list` 只增加 `DOMAIN,mirrors.ustc.edu.cn`，将选定镜像交给 CN；没有把整个 `ustc.edu.cn` 或 `edu.cn` 放行，也不改变 GitHub 和其他未知请求的最终代理策略。

## Homebrew 配置

在 Apple Silicon 的默认安装位置，建议使用 `/opt/homebrew/etc/homebrew/brew.env`，使交互终端、IDE 和其他 CLI 启动的 brew 都能读取。不要在这个文件中加 `export` 或 shell 命令：

```ini
HOMEBREW_API_DOMAIN=https://mirrors.ustc.edu.cn/homebrew-bottles/api
HOMEBREW_BOTTLE_DOMAIN=https://mirrors.ustc.edu.cn/homebrew-bottles
```

Homebrew 支持前缀级配置文件，用户级配置可能具有更高优先级；具体规则见 [Homebrew 环境说明](https://docs.brew.sh/Manpage#environment)。确认 `brew config` 显示两个镜像值，并用 `brew fetch --verbose <formula>` 检查实际地址。已经启动的安装进程不会因为文件被修改而重新载入环境；后续启动的 brew 命令才会读取新配置。

保留默认校验和官方回退机制。API 或 Bottle 镜像缺少文件时，Homebrew 可以回到默认上游。该配置主要加速元数据和预编译包；厂商 Cask 安装包、源码 URL 和第三方 tap 不保证由这个镜像覆盖。`HOMEBREW_BREW_GIT_REMOTE` 只控制 brew 自身的 Git 更新，本次没有更换。

## 验证

镜像的 API、mermaid-cli 与 icu4c 安装包在接入时均返回成功状态。验证本机实际规则：

```sh
surge-cli rule explain mirrors.ustc.edu.cn
```

应为 `cn.list → CN → DIRECT`。同时检查 `unknown.ustc.edu.cn`、`mirrors.ustc.edu.cn.attacker.invalid` 仍为最终代理，Google 服务仍使用自己的分组。小文件测速只代表采样时的连接表现，不保证完整下载始终保持该速度。

## 恢复

从 brew.env 删除上述两个变量，即恢复默认 API 和 Bottle 源；如果文件原有其他配置，应予保留。CN 的精确镜像规则可以单独保留，不会影响未匹配请求。
