# Upstream update proposal

CN additions expand direct access and require review. No automatic merge.

## google: +2 / -0

Added:

```
DOMAIN-SUFFIX,doubleclick.ne.jp
DOMAIN-SUFFIX,youtube-3rd-party.com
```

## ai: +1 / -0

Added:

```
DOMAIN,geminiweb-pa.clients6.google.com
```

## cn: +3 / -0

Added:

```
DOMAIN-SUFFIX,71edge.com
DOMAIN-SUFFIX,71edge.net
DOMAIN-SUFFIX,wxlivecdn.com
```

## Reviewed integration — 2026-12-24 (SGT)

Freshly fetched all four sources through `scripts/rules.py update`; their snapshots and lock hashes match the reviewed Dot patch based on main33fc6f4. PR#18 is an older Google-only candidate and must be superseded rather than merged as-is. No generated rule deletions; no group/order or pre-adblock exception changes. Apple raw metadata changed but its effective domain rules did not.

- Google adds `doubleclick.ne.jp` and `youtube-3rd-party.com`.
- Upstream Google also adds `g.ai`; exclude it from the Google source and persist `DOMAIN-SUFFIX,g.ai` locally in AI-Services. It keeps its existing policy on future syncs.
- AI upstream adds exact `geminiweb-pa.clients6.google.com`; the earlier Google AI rule continues winning.
- CN adds only `71edge.com`, `71edge.net`, `wxlivecdn.com`. Review references: [Sukka domestic source](https://ruleset.skk.moe/List/non_ip/domestic.conf), [v2fly iQIYI](https://github.com/v2fly/domain-list-community/blob/master/data/iqiyi), [v2fly Tencent](https://github.com/v2fly/domain-list-community/blob/master/data/tencent), and [iQIYI service list](https://github.com/1-stream/1stream-public-utils/blob/main/stream.text.list). These support service classification of the iQIYI and WeChat live CDN suffixes, not a blanket allowance for shared cloud/CDN platforms. No IP or ASN rules added.
- Eight local Muse/Meta login rules are added separately to AI-Services; see [MUSE.md](MUSE.md). They are not upstream additions. `meta.ai` was already present.

Generated counts after integration: Google1133, AI79, CN887; other lists unchanged. Build/check, routing regression tests and Mac Surge syntax validation are required before merge. Local profile settings and account data are not part of the repository update.
