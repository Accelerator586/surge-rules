# Reviewed upstream update — 2026-12-14

Downloaded current Sukka snapshots and the v2fly Google family. CN changes were reviewed manually; no automatic merge.

The upstream identification marker changed spelling; both known markers are filtered from every service list.

## cn: +6 / -0

Added:

```
DOMAIN,app.jianguoyun.com
DOMAIN,challenges.cloudflare-cn.com
DOMAIN,comet.jianguoyun.com
DOMAIN-SUFFIX,dittocdn.com
DOMAIN-SUFFIX,goproxy.cn
DOMAIN-SUFFIX,shangri-la.com
```

## ai: +6 / -1

Added:

```
DOMAIN,aicode.googleapis.com
DOMAIN,bridge.claudeusercontent.com
DOMAIN,claude.site
DOMAIN,cloud.zed.dev
DOMAIN,daily-cloudcode-pa.sandbox.googleapis.com
DOMAIN-SUFFIX,opencode.ai
```

Removed:

```
DOMAIN,inference.codeium.com
```

## apple: +0 / -0

Google: 1,131 domain rules across 19 recursively resolved files; two regular expressions omitted. @cn attributes never imply direct access. Google brand TLDs are explicitly constrained; .app/.dev are not imported as whole suffixes.
