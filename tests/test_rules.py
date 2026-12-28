import importlib.util
import contextlib
import io
import tarfile
from pathlib import Path
import tempfile
import shutil
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("rules", ROOT / "scripts/rules.py")
rules = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rules)


class RulesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.policy, cls.groups, _ = rules.collect()

    def test_expected_services(self):
        cases = {"juejin.cn": "cn-allow", "api.juejin.cn": "cn-allow",
                 "www.baidu.com": "cn", "www.jd.com": "cn", "www.bilibili.com": "cn",
                 "www.taobao.com": "cn", "www.qq.com": "cn", "api.deepseek.com": "cn",
                 "update.todesk.com": "cn",
                 "api.openai.com": "chatgpt", "api.anthropic.com": "ai", "openrouter.ai": "ai",
                 "cursor.com": "ai", "api2.cursor.sh": "ai", "perplexity.ai": "ai",
                 "gemini.google.com": "google-ai", "generativelanguage.googleapis.com": "google-ai",
                 "copilot.microsoft.com": "ai", "api.github.com": "github",
                 "github.com": "github", "stripe.com": "proxy", "www.apple.com": "apple",
                 "icloud.com": "apple", "parsec.app": "parsec",
                 "encryptedsni.com": "encrypted-sni", "pagead2.googlesyndication.com": "reject"}
        for host, expected in cases.items():
            with self.subTest(host=host):
                self.assertEqual(rules.explain(host, self.groups)[0], expected)

    def test_reviewed_upstream_routing_boundaries(self):
        cases = {
            "g.ai": "ai", "sub.g.ai": "ai", "g.ai.invalid": "final",
            "doubleclick.ne.jp": "google", "youtube-3rd-party.com": "google",
            "geminiweb-pa.clients6.google.com": "google-ai",
            "71edge.com": "cn", "sub.71edge.net": "cn", "pull-m1.wxlivecdn.com": "cn",
            "71edge.com.invalid": "final", "wxlivecdn.com.invalid": "final",
            "chatgpt.com": "chatgpt", "api.openai.com": "chatgpt",
        }
        for host, expected in cases.items():
            with self.subTest(host=host):
                self.assertEqual(rules.explain(host, self.groups)[0], expected)
        self.assertNotIn(("DOMAIN-SUFFIX", "g.ai"), self.groups["google"])
        self.assertIn(("DOMAIN-SUFFIX", "g.ai"), self.groups["ai"])
        local_ai, _ = rules.parse((ROOT / "rules/ai.list").read_text(), group="ai", policy=self.policy)
        self.assertIn(("DOMAIN-SUFFIX", "g.ai"), local_ai)
        proposed, _ = rules.parse_google_bundle(rules.dump_json({"schema": 1, "files": {
            "google": "google.com\ng.ai\nfull:g.ai\n"}}).encode(), self.policy)
        self.assertEqual(proposed, {("DOMAIN-SUFFIX", "google.com")})


    def test_muse_entry_and_meta_login_share_ai_policy(self):
        for host in ["muse.ai", "applink.muse.ai", "gateway.meta.ai", "edge-chat.meta.ai",
                     "h.metaaiusercontent.com", "scontent.metaaiusercontent.com",
                     "auth.meta.com", "login.od.auth.meta.com", "accountscenter.meta.com",
                     "gateway.accountscenter.meta.com",
                     "accountscenter.facebook.com", "www.facebook.com", "web.facebook.com",
                     "connect.facebook.net"]:
            with self.subTest(host=host):
                self.assertEqual(rules.explain(host, self.groups)[0], "ai")
        for host in ["muse.ai.invalid", "unrelated.meta.com", "unrelated.facebook.com",
                     "www.instagram.com", "unrelated.fbcdn.net", "auth.meta.com.invalid",
                     "facebook.com", "meta.com", "instagram.com", "fbcdn.net",
                     "sub.www.facebook.com", "sub.accountscenter.meta.com"]:
            with self.subTest(host=host):
                self.assertEqual(rules.explain(host, self.groups)[0], "final")
        groups = {g: set(v) for g, v in self.groups.items()}
        groups["reject"].add(("DOMAIN", "connect.facebook.net"))
        self.assertEqual(rules.explain("connect.facebook.net", groups)[0], "reject")
        self.assertEqual(rules.explain("chatgpt.com", self.groups)[0], "chatgpt")

    def test_chatgpt_api_codex_assets_and_sora_share_dedicated_policy(self):
        self.assertEqual(self.policy["policies"]["chatgpt"], "ChatGPT")
        for host in ["chat.com", "chatgpt.com", "ws.chatgpt.com", "ab.chatgpt.com",
                     "sora.chatgpt.com", "auth.openai.com", "api.openai.com",
                     "platform.openai.com", "cdn.oaistatic.com", "files.oaiusercontent.com",
                     "ab.oaistatsig.com", "cdn.openaimerge.com", "sora.com"]:
            with self.subTest(host=host):
                self.assertEqual(rules.explain(host, self.groups)[0], "chatgpt")
        for host, expected in [("api.anthropic.com", "ai"), ("claude.ai", "ai"),
                               ("gemini.google.com", "google-ai"),
                               ("api.github.com", "github"),
                               ("chatgpt.com.attacker.invalid", "final"),
                               ("not-openai.invalid", "final"),
                               ("203.0.113.123", "final")]:
            with self.subTest(host=host):
                self.assertEqual(rules.explain(host, self.groups)[0], expected)
        snippet = rules.render()["surge-rules.conf"]
        self.assertLess(snippet.index("/chatgpt.list,"), snippet.index("/ai.list,"))

    def test_bilibili_redirect_cdns_use_reviewed_cn_boundaries(self):
        for host in ["www.bilibili.com", "api.bilibili.com",
                     "upos-sz-mirrorhwo1.bilivideo.com", "txl6.nexitech.cn",
                     "nexitech.cn", "other-node.nexitech.cn",
                     "video-node.edge.mountaintoys.cn", "another-node.edge.mountaintoys.cn"]:
            with self.subTest(host=host):
                self.assertEqual(rules.explain(host, self.groups)[0], "cn")
        for host in ["nexitech.cn.attacker.invalid", "notnexitech.cn", "mountaintoys.cn",
                     "unrelated.mountaintoys.cn", "otheredge.mountaintoys.cn",
                     "edge.mountaintoys.cn.attacker.invalid"]:
            with self.subTest(host=host):
                self.assertEqual(rules.explain(host, self.groups)[0], "final")

    def test_reviewed_nexitech_parent_imports_without_broadening_other_domains(self):
        imported, skipped = rules.parse(
            "DOMAIN-SUFFIX,nexitech.cn\nDOMAIN,positive.example.cn\n",
            group="cn", policy=self.policy, upstream=True)
        self.assertEqual(imported, {("DOMAIN-SUFFIX", "nexitech.cn"),
                                    ("DOMAIN", "positive.example.cn")})
        self.assertEqual(skipped, {})
        groups = {g: set(v) for g, v in self.groups.items()}
        groups["cn"].update(imported)
        for host in ["nexitech.cn", "txl6.nexitech.cn", "new-node.nexitech.cn"]:
            self.assertEqual(rules.explain(host, groups)[0], "cn")
        for host in ["nexitech.cn.invalid", "notnexitech.cn", "unrelated.mountaintoys.cn"]:
            self.assertEqual(rules.explain(host, groups)[0], "final")

    def test_unknown_and_keyword_lookalikes_stay_proxy(self):
        for host in ["random-service.invalid", "unrelated-baidu-check.invalid",
                     "baidu.com.attacker.invalid", "openai.com.attacker.invalid",
                     "unknown-service.com.cn", "203.0.113.123", "2001:db8::123"]:
            with self.subTest(host=host):
                self.assertEqual(rules.explain(host, self.groups)[0], "final")

    def test_google_ai_pages_redirects_and_message_apis_share_one_policy(self):
        self.assertEqual(self.policy["policies"]["google-ai"], "Google")
        for host in ["gemini.google.com", "gemini.gstatic.com", "gemini.google",
                     "geminiweb-pa.clients6.google.com", "geminiweb-pa.clients.google.com",
                     "notebook.google.com", "notebook.google", "notebooklm.google",
                     "notebooklm.google.com", "notebooklm-pa.googleapis.com",
                     "notebooklm.googleapis.com", "labstailwind.pa.googleapis.com",
                     "aistudio.google.com", "alkalimakersuite-pa.clients6.google.com",
                     "stitch.google.com", "stitch.withgoogle.com",
                     "generativelanguage.googleapis.com"]:
            with self.subTest(host=host):
                self.assertEqual(rules.explain(host, self.groups)[0], "google-ai")
        for host in ["antigravity.google", "api.antigravity.google",
                     "antigravity-unleash.goog", "antigravity-pa.googleapis.com",
                     "antigravity.googleapis.com", "daily-cloudcode-pa.googleapis.com",
                     "cloudcode-pa.googleapis.com", "cloudaicompanion.googleapis.com",
                     "aicode.googleapis.com", "aida.googleapis.com",
                     "jetski-webchannel.googleapis.com"]:
            with self.subTest(host=host):
                self.assertEqual(rules.explain(host, self.groups)[0], "google-ai")
        for host in ["www.google.com", "unrelated.clients6.google.com",
                     "unrelated.googleapis.com", "chatgpt.com", "claude.ai"]:
            with self.subTest(host=host):
                self.assertNotEqual(rules.explain(host, self.groups)[0], "google-ai")
        self.assertEqual(rules.explain("notebook.google.com.attacker.invalid", self.groups)[0], "final")
        snippet = rules.render()["surge-rules.conf"]
        self.assertLess(snippet.index("/google-ai.list,"), snippet.index("/ai.list,"))

    def test_xiaomi_account_interconnect_and_device_services_use_cn(self):
        for host in ["account.xiaomi.com", "api.account.xiaomi.com",
                     "static.account.xiaomi.com", "cn-device.interconnect.miui.com",
                     "hyperos.mi.com", "api.io.mi.com", "miot-spec.org", "miwifi.com",
                     "mifile.cn", "mi-img.com", "mipush.com", "xiaomiwear.com", "mios.cn"]:
            with self.subTest(host=host):
                self.assertEqual(rules.explain(host, self.groups)[0], "cn")
        for host in ["xiaomi.com.attacker.invalid", "not-xiaomi.invalid", "miui.com.attacker.invalid"]:
            with self.subTest(host=host):
                self.assertEqual(rules.explain(host, self.groups)[0], "final")

    def test_wechat_public_services_and_miniprograms_use_cn(self):
        for host in ["servicewechat.com", "res.servicewechat.com", "wechat.com", "wechatpay.com",
                     "wechatlegal.net", "wechatos.net", "weixin.com", "weixinbridge.com",
                     "weixinsxy.com", "mp.weixin.qq.com", "search.wxqcloud.qq.com"]:
            with self.subTest(host=host):
                self.assertEqual(rules.explain(host, self.groups)[0], "cn")
        for host in ["servicewechat.com.attacker.invalid", "fake-wechat.invalid"]:
            with self.subTest(host=host):
                self.assertEqual(rules.explain(host, self.groups)[0], "final")

    def test_only_domain_rules_are_published(self):
        self.assertGreater(len(self.groups["cn"]), 100)
        for entries in self.groups.values():
            for kind, name in entries:
                self.assertIn(kind, rules.TYPES)
                self.assertNotEqual(name, self.policy["ignored_source_domain"])

    def test_local_rules_cannot_enable_keywords_processes_or_ips(self):
        for line in ["DOMAIN-KEYWORD,baidu", "PROCESS-NAME,curl", "GEOIP,CN",
                     "IP-ASN,4134", "IP-CIDR,0.0.0.0/0", "RULE-SET,https://example.com/a",
                     "DOMAIN-SUFFIX,com.cn", "DOMAIN,1.2.3.4", "DOMAIN,example.com,DIRECT"]:
            with self.subTest(line=line), self.assertRaises(ValueError):
                rules.parse(line, group="cn", policy=self.policy)

    def test_suffix_matches_at_label_boundary(self):
        entry = ("DOMAIN-SUFFIX", "baidu.com")
        self.assertTrue(rules.matches("news.baidu.com", entry))
        self.assertFalse(rules.matches("evilbaidu.com", entry))
        self.assertFalse(rules.matches("baidu.com.invalid", entry))

    def test_reviewed_cn_allow_precedes_adblock_without_broadening_matches(self):
        groups = {group: set(entries) for group, entries in self.groups.items()}
        groups["reject"].add(("DOMAIN-SUFFIX", "juejin.cn"))
        for host in ["juejin.cn", "api.juejin.cn"]:
            self.assertEqual(rules.explain(host, groups)[0], "cn-allow")
        for host in ["juejin.cn.attacker.invalid", "fake-juejin.cn"]:
            self.assertEqual(rules.explain(host, groups)[0], "final")
        snippet = rules.render()["surge-rules.conf"]
        active = [line for line in snippet.splitlines() if line and not line.startswith("#")]
        self.assertIn("/cn-allow.list,CN,no-resolve,", active[0])
        with self.assertRaises(ValueError):
            rules.parse("DOMAIN-SUFFIX,com.cn", group="cn-allow", policy=self.policy)

    def test_console_proxy_allow_is_exact_and_precedes_adblock(self):
        groups = {group: set(entries) for group, entries in self.groups.items()}
        console_hosts = ["analytics.google.com", "firebaseanalytics.googleapis.com",
                         "analyticsadmin.googleapis.com", "analyticsdata.googleapis.com",
                         "analyticsreporting.googleapis.com", "crashlytics-pa.clients6.google.com",
                         "firebasecrashlytics.clients6.google.com"]
        for host in console_hosts:
            groups["reject"].add(("DOMAIN-SUFFIX", host))
            self.assertEqual(rules.explain(host, groups)[0], "google-allow")
        groups["reject"].add(("DOMAIN-SUFFIX", "google-analytics.com"))
        self.assertEqual(rules.explain("www.google-analytics.com", groups)[0], "reject")
        self.assertEqual(rules.explain("sub.analytics.google.com", groups)[0], "reject")
        self.assertEqual(rules.explain("analytics.google.com.attacker.invalid", groups)[0], "final")
        with self.assertRaises(ValueError):
            rules.parse("DOMAIN-SUFFIX,google.com", group="proxy-allow", policy=self.policy)
        snippet = rules.render()["surge-rules.conf"]
        self.assertLess(snippet.index("/proxy-allow.list,"), snippet.index("/reject.list,"))

    def test_developer_console_data_and_seller_services_have_dedicated_policy(self):
        self.assertEqual(self.policy["policies"]["proxy-allow"], "Developer")
        cases = ["console.firebase.google.com", "firebaseanalytics.clients6.google.com",
                 "firebasecrashlytics.googleapis.com", "crashlytics-pa.clients6.google.com",
                 "firebasecrashlytics.clients6.google.com", "firestore.googleapis.com",
                 "firebasestorage.googleapis.com", "firebaseappdistribution.googleapis.com",
                 "play.google.com", "playconsole.google.com", "androidpublisher.googleapis.com",
                 "playdeveloperreporting.googleapis.com", "playconsolestatsfrontend-pa.clients6.google.com",
                 "seller.samsungapps.com", "devapi.samsungapps.com", "account.samsung.com",
                 "accounts.google.com"]
        groups = {group: set(entries) for group, entries in self.groups.items()}
        for host in cases:
            groups["reject"].add(("DOMAIN-SUFFIX", host))
            with self.subTest(host=host):
                expected = "proxy-allow" if host.endswith(("samsung.com", "samsungapps.com")) else "google-allow"
                self.assertEqual(rules.explain(host, groups)[0], expected)
        for host in ["random.analytics.invalid", "seller.samsungapps.com.attacker.invalid"]:
            self.assertEqual(rules.explain(host, groups)[0], "final")
        self.assertEqual(rules.explain("pagead2.googlesyndication.com", groups)[0], "reject")

    def test_new_developer_domain_requires_matching_evidence(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "repo"
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", "__pycache__"))
            with (root / "rules/proxy-allow.list").open("a") as f:
                f.write("\nDOMAIN,unreviewed.example.com\n")
            with self.assertRaisesRegex(ValueError, "evidence registry differ"):
                rules.collect(root)

    def test_google_family_uses_google_after_adblock(self):
        self.assertEqual(self.policy["policies"]["google"], "Google")
        self.assertEqual(self.policy["policies"]["google-allow"], "Google")
        for host in ["console.cloud.google.com", "cloudconsole-pa.clients6.google.com",
                     "payments.google.com", "wallet.google.com", "www.google.com.hk",
                     "dl.google.com", "maven.google.com", "storage.googleapis.com",
                     "pub.dev", "dart.dev", "flutter.dev", "www.youtube.com",
                     "rr1.googlevideo.com", "fonts.googleapis.com", "fonts.gstatic.cn",
                     "www.gstatic.cn", "api.service.goog", "registry.google",
                     "fcm.googleapis.com", "example.firebaseapp.com", "example.web.app"]:
            with self.subTest(host=host):
                group = rules.explain(host, self.groups)[0]
                self.assertIn(group, {"google", "google-allow", "google-ai"})
                self.assertEqual(self.policy["policies"][group], "Google")
        groups = {g: set(v) for g, v in self.groups.items()}
        groups["reject"].add(("DOMAIN-SUFFIX", "google-analytics.com"))
        self.assertEqual(rules.explain("www.google-analytics.com", groups)[0], "reject")
        groups["reject"].add(("DOMAIN", "analytics.google.com"))
        self.assertEqual(rules.explain("analytics.google.com", groups)[0], "google-allow")
        for host in ["unrelated.dev", "unrelated.app", "unrelated.cn",
                     "google.com.attacker.invalid", "notgoogle.com"]:
            self.assertEqual(rules.explain(host, self.groups)[0], "final")
        self.assertEqual(rules.explain("lf3-package.vlabstatic.com", self.groups)[0], "cn")
        for tld in ["app", "dev", "com", "cn"]:
            with self.assertRaises(ValueError):
                rules.parse("DOMAIN-SUFFIX," + tld, group="google", policy=self.policy)
        with self.assertRaises(ValueError):
            rules.parse("DOMAIN-SUFFIX,google.com", group="google-allow", policy=self.policy)

    def test_github_services_share_one_policy_without_shared_cloud_suffixes(self):
        self.assertEqual(self.policy["policies"]["github"], "GitHub")
        for host in ["github.com", "api.github.com", "ssh.github.com", "codeload.github.com",
                     "raw.githubusercontent.com", "objects.githubusercontent.com",
                     "release-assets.githubusercontent.com", "pkg-containers.githubusercontent.com",
                     "avatars.githubusercontent.com", "github.githubassets.com", "ghcr.io",
                     "example.github.io", "vscode.github.dev", "githubstatus.com",
                     "api.githubcopilot.com", "copilot-proxy.githubusercontent.com",
                     "github-api.arkoselabs.com", "github-cloud.s3.amazonaws.com",
                     "github-production-release-asset-2e65be.s3.amazonaws.com",
                     "productionresultssa19.blob.core.windows.net",
                     "copilotprodattachments.blob.core.windows.net"]:
            with self.subTest(host=host):
                self.assertEqual(rules.explain(host, self.groups)[0], "github")
        for host in ["github.com.attacker.invalid", "notgithub.com",
                     "githubusercontent.com.attacker.invalid", "unrelated.s3.amazonaws.com",
                     "unrelated.blob.core.windows.net", "npmjs.org", "registry.npmjs.org"]:
            with self.subTest(host=host):
                self.assertEqual(rules.explain(host, self.groups)[0], "final")
        groups = {g: set(v) for g, v in self.groups.items()}
        groups["reject"].add(("DOMAIN", "collector.github.com"))
        self.assertEqual(rules.explain("collector.github.com", groups)[0], "reject")
        self.assertEqual(rules.explain("mirrors.ustc.edu.cn", groups)[0], "cn")
        fragment = rules.render()["surge-rules.conf"]
        self.assertLess(fragment.index("/github.list,"), fragment.index("/ai.list,"))
        self.assertLess(fragment.index("/github.list,"), fragment.index("/proxy.list,"))

    def test_google_include_conversion_is_bounded_and_fails_closed(self):
        bundle = {"schema": 1, "files": {"google": "include:firebase\nexample.com @cn\nfull:only.example.org @ads\nregexp:foo\n",
                                         "firebase": "firebaseapp.com\n"}}
        parsed, skipped = rules.parse_google_bundle(rules.dump_json(bundle).encode(), self.policy)
        self.assertIn(("DOMAIN-SUFFIX", "firebaseapp.com"), parsed)
        self.assertIn(("DOMAIN", "only.example.org"), parsed)
        self.assertEqual(skipped, {"REGEXP": 1})
        for files in [{"google": "include:missing"}, {"google": "include:google"},
                      {"google": "include:firebase:cn", "firebase": "firebaseapp.com"}]:
            with self.subTest(files=files), self.assertRaises(ValueError):
                rules.google_dependencies(files)
        with self.assertRaises(ValueError):
            rules.parse_google_bundle(rules.dump_json({"schema": 1, "files": {"google": "keyword:google"}}).encode(), self.policy)

    def test_google_archive_keeps_only_dependency_files_and_filters_source_markers(self):
        archive = io.BytesIO()
        with tarfile.open(fileobj=archive, mode="w:gz") as tar:
            for path, text in {"repo/data/google": "include:firebase\ngoogle.com\n",
                               "repo/data/firebase": "firebaseapp.com\n",
                               "repo/data/unrelated": "unrelated.invalid\n"}.items():
                data = text.encode()
                info = tarfile.TarInfo(path)
                info.size = len(data)
                tar.addfile(info, io.BytesIO(data))
        with patch.object(rules, "download", return_value=archive.getvalue()):
            data = rules.source_snapshot({"format": "v2fly-google", "url": rules.GOOGLE_ARCHIVE})
        parsed, _ = rules.parse_google_bundle(data, self.policy)
        self.assertEqual(parsed, {("DOMAIN-SUFFIX", "google.com"), ("DOMAIN-SUFFIX", "firebaseapp.com")})
        markers = [self.policy["ignored_source_domain"], *self.policy["ignored_source_domains"]]
        parsed, skipped = rules.parse("DOMAIN,positive.example.com\n" + "\n".join(
            "DOMAIN," + host for host in markers), group="cn", policy=self.policy, upstream=True)
        self.assertEqual(parsed, {("DOMAIN", "positive.example.com")})
        self.assertEqual(skipped, {"EXCLUDED": len(markers)})

    def test_build_is_reproducible_and_every_remote_rule_is_no_resolve(self):
        self.assertEqual(rules.render(), rules.render())
        snippet = rules.render()["surge-rules.conf"]
        active = [x for x in snippet.splitlines() if x and not x.startswith("#")]
        self.assertEqual(active[-1], "FINAL,Proxy,dns-failed")
        self.assertTrue(all(",no-resolve," in x for x in active[:-1]))

    def test_tampered_source_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "repo"
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", "__pycache__"))
            (root / "vendor/sukka/domestic.conf").write_text("DOMAIN-SUFFIX,com\n")
            with self.assertRaisesRegex(ValueError, "integrity mismatch"):
                rules.collect(root)

    def test_failed_upstream_update_does_not_change_pinned_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "repo"
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", "__pycache__"))
            original = (root / "sources.lock.json").read_bytes()
            with patch.object(rules, "source_snapshot", side_effect=[b"DOMAIN,example.com\n", OSError("offline")]):
                with self.assertRaises(OSError):
                    rules.update(root)
            self.assertEqual((root / "sources.lock.json").read_bytes(), original)
            self.assertEqual((root / "vendor/sukka/domestic.conf").read_bytes(),
                             (ROOT / "vendor/sukka/domestic.conf").read_bytes())

    def test_successful_update_creates_report_in_fresh_checkout(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "repo"
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", "__pycache__"))
            if (root / "docs").exists():
                shutil.rmtree(root / "docs")
            source = rules.read_json(root / "sources.lock.json")["sources"]
            payloads = [(root / item["snapshot"]).read_bytes() for item in source]
            payloads[0] += b"\nDOMAIN-SUFFIX,new-domestic.example.com\n"
            with patch.object(rules, "source_snapshot", side_effect=payloads), contextlib.redirect_stdout(io.StringIO()):
                self.assertTrue(rules.update(root))
            rules.build(root, check=True)
            report = (root / "docs/UPSTREAM-UPDATE.md").read_text()
            self.assertIn("new-domestic.example.com", report)
            self.assertIn("require review", report)


if __name__ == "__main__":
    unittest.main()
