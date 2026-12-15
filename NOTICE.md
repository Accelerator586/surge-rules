# Sources and modifications

The snapshots in `vendor/sukka/` originate from [SukkaW/Surge](https://github.com/SukkaW/Surge), authored and maintained by Sukka and contributors, under GNU AGPL version 3. The full license is in `LICENSE`.

Initial generated snapshot: `SukkaLab/ruleset.skk.moe@fa49240ecc8567c79319ff347e8cd04c9b940939`, built from `SukkaW/Surge@d46d9ca1a28e74f2a40f6c0bae93569f85c3aa75`. That generated GitHub mirror is marked archived; it is used only for reproducible initial import. Future update proposals fetch the official Ruleset Server URLs recorded in `sources.lock.json`, not the archived mirror.

Modified distribution: keep only DOMAIN and DOMAIN-SUFFIX rules; remove the upstream identification domain; omit broad public suffix and shared-cloud entries listed in `policy.json`; omit the shared GitHub API hostname from the AI source; add the public service rules in `rules/`; deduplicate and sort. No upstream process, keyword, URL, or IP rule enters the generated service lists.

The repository's scripts, documentation, additions, and generated distributions are provided under GNU AGPL version 3. Source bytes and SHA-256 hashes are retained so the published lists can be reproduced offline.

Google domain data in `vendor/v2fly/google.json` is the recursively referenced `data/google` family from [v2fly/domain-list-community](https://github.com/v2fly/domain-list-community), copyright V2Ray and contributors, under the MIT License retained in `vendor/v2fly/LICENSE`. Plain domains become DOMAIN-SUFFIX, full: entries become DOMAIN, include edges are resolved, attributes do not select an egress, and regular expressions are omitted. Only explicitly reviewed Google brand TLDs are permitted; general registries remain excluded. The JSON snapshot preserves original text for offline reproduction; SHA-256 is in sources.lock.json.

The manually reviewed GitHub rules in `rules/github.list` adapt `data/github` (blob `4047e0cd3ce653b882a74e9e8b8af0bcce633bf5`) and `data/github-copilot` (blob `6435f5a70241da0ed85706219fb08373e20ca9c4`) from v2fly/domain-list-community under the MIT License retained in `vendor/v2fly/LICENSE`. Plain domains become suffix rules; full: hosts remain exact, including shared-cloud endpoints. The npmjs include is not imported. These classification rules follow advertising and do not constitute an adblock exemption. Legacy proxy.list entries remain for older clients.
