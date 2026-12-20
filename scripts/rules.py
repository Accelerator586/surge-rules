#!/usr/bin/env python3
"""Build and audit domain-only Surge rules with Python's standard library."""
import argparse
from collections import Counter
import hashlib
import ipaddress
import json
from pathlib import Path
import re
import sys
import urllib.request
import io
import tarfile

ROOT = Path(__file__).resolve().parents[1]
TYPES = {"DOMAIN", "DOMAIN-SUFFIX"}
# Service groups precede the general proxy override, and all precede CN.
ORDER = ["cn-allow", "google-allow", "proxy-allow", "reject", "google-ai", "google", "github", "chatgpt", "ai", "apple", "parsec", "encrypted-sni", "proxy", "cn"]
# Brand TLDs owned by Google, never general registries such as .app or .dev.
GOOGLE_TLDS = {"android", "chrome", "dclk", "gbiz", "gle", "gmail", "goog", "google", "guge",
               "hangout", "nexus", "youtube", "xn--flw351e", "xn--qcka1pmc"}
GOOGLE_ARCHIVE = "https://codeload.github.com/v2fly/domain-list-community/tar.gz/refs/heads/master"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump_json(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def domain(value):
    value = value.strip().rstrip(".").lower().encode("idna").decode("ascii")
    if len(value) > 253 or "." not in value:
        raise ValueError(f"Not a service domain: {value!r}")
    try:
        ipaddress.ip_address(value)
    except ValueError:
        pass
    else:
        raise ValueError(f"IP address is not a domain rule: {value}")
    if not all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", p)
               for p in value.split(".")):
        raise ValueError(f"Invalid domain: {value!r}")
    return value


def exclusions(policy, group):
    # Single-label and public suffix exceptions are skipped before domain().
    if group == "cn-allow":
        group = "cn"
    return {v.encode("idna").decode("ascii").lower()
            for v in policy.get("exclude", {}).get(group, [])}


def parse(text, *, group, policy, upstream=False):
    result, skipped = set(), Counter()
    excluded = exclusions(policy, group)
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        parts = [p.strip() for p in line.split(",")]
        kind = parts[0]
        if kind not in TYPES:
            if upstream:
                skipped[kind] += 1
                continue
            raise ValueError(f"{group}:{number}: Forbidden rule type: {kind}")
        if len(parts) != 2:
            raise ValueError(f"{group}:{number}: Expected TYPE,domain; no policy or flags")
        if group in {"proxy-allow", "google-allow"} and kind != "DOMAIN":
            raise ValueError(f"{group}:{number}: Pre-adblock proxy exceptions require exact DOMAIN rules")
        name = parts[1].rstrip(".").lower().encode("idna").decode("ascii")
        ignored = {policy["ignored_source_domain"], *policy.get("ignored_source_domains", [])}
        if name in ignored or name in excluded:
            if not upstream:
                raise ValueError(f"{group}:{number}: Excluded domain: {name}")
            skipped["EXCLUDED"] += 1
            continue
        if not (group == "google" and kind == "DOMAIN-SUFFIX" and name in GOOGLE_TLDS):
            name = domain(name)
        result.add((kind, name))
    return result, dict(sorted(skipped.items()))


def collect(root=ROOT):
    policy = read_json(root / "policy.json")
    lock = read_json(root / "sources.lock.json")
    if set(policy["groups"]) != set(ORDER):
        raise ValueError("Unexpected group registry")
    groups, audit = {}, {}
    for group in ORDER:
        rules, _ = parse((root / "rules" / f"{group}.list").read_text(),
                         group=group, policy=policy)
        groups[group] = rules
    evidence = read_json(root / "developer-sources.json")
    recorded = [domain(host) for entry in evidence["entries"] for host in entry["hosts"]]
    if evidence.get("schema") != 1 or not recorded or len(recorded) != len(set(recorded)):
        raise ValueError("Invalid or duplicate developer-domain evidence")
    published = {name for group in ["proxy-allow", "google-allow"] for _, name in groups[group]}
    if not published or published != set(recorded):
        raise ValueError("Developer domains and evidence registry differ; update developer-sources.json")
    if any(not entry.get("evidence") or not entry.get("references") for entry in evidence["entries"]):
        raise ValueError("Developer domain evidence requires a reason and source reference")
    for source in lock["sources"]:
        path = root / source["snapshot"]
        if not path.resolve().is_relative_to((root / "vendor").resolve()):
            raise ValueError("Source snapshot must live inside vendor/")
        data = path.read_bytes()
        if digest(data) != source["sha256"]:
            raise ValueError(f"Source integrity mismatch: {source['snapshot']}")
        if source.get("format") == "v2fly-google":
            rules, skipped = parse_google_bundle(data, policy)
        else:
            rules, skipped = parse(data.decode("utf-8"), group=source["id"],
                                   policy=policy, upstream=True)
        if len(rules) < source["minimum_domains"]:
            raise ValueError(f"Source unexpectedly empty/small: {source['id']}")
        groups[source["id"]].update(rules)
        audit[source["id"]] = {"sha256": source["sha256"],
                                "accepted": len(rules), "skipped": skipped}
    if not groups["cn"] or not groups["ai"]:
        raise ValueError("Missing positive controls: CN and AI must be nonempty")
    if not all(any(matches(name, rule) for rule in groups["google"])
               for _, name in groups["google-allow"]):
        raise ValueError("Google exceptions must belong to the Google source family")
    return policy, groups, audit


def matches(host, rule):
    kind, name = rule
    return host == name or (kind == "DOMAIN-SUFFIX" and host.endswith("." + name))


def explain(host, groups):
    host = host.rstrip(".").lower()
    for group in ORDER:
        for rule in sorted(groups[group]):
            if matches(host, rule):
                return group, ",".join(rule)
    return "final", "FINAL,Proxy,dns-failed"


def render(root=ROOT):
    policy, groups, audit = collect(root)
    result = {}
    for group in ORDER:
        lines = ["# Generated by scripts/rules.py; edit rules/ instead.",
                 "# SPDX-License-Identifier: AGPL-3.0-only",
                 "# Domain-only classification; unmatched requests use FINAL proxy."]
        lines += [",".join(rule) for rule in sorted(groups[group], key=lambda r: (r[1], r[0]))]
        result[f"{group}.list"] = "\n".join(lines) + "\n"
    result["manifest.json"] = dump_json({"schema": 1, "counts": {g: len(groups[g]) for g in ORDER},
                                          "source_audit": audit})
    base = f"https://raw.githubusercontent.com/{policy['repository']}/main/dist"
    lines = ["# Insert into your existing [Rule] section; keep private LAN/home rules locally.",
             "# Put cn-allow.list, google-allow.list and proxy-allow.list BEFORE any external advertising rules.",
             "# Put the remaining subscriptions AFTER external advertising rules.",
             "# Keep the existing Figma-specific rules before these general service rules."]
    for group in ORDER:
        lines.append(f"RULE-SET,{base}/{group}.list,{policy['policies'][group]},no-resolve,update-interval=3600")
    lines.append("FINAL,Proxy,dns-failed")
    result["surge-rules.conf"] = "\n".join(lines) + "\n"
    # Credential-free profile for Surge syntax validation, not a production proxy.
    profile = ["[General]", "[Proxy Group]"]
    for name in sorted(set(policy["policies"].values()) - {"REJECT"}):
        profile.append(f"{name} = select, DIRECT")
    profile.extend(["[Rule]"])
    for group in ORDER:
        profile.append(f"RULE-SET,{group}.list,{policy['policies'][group]},no-resolve")
    profile.append("FINAL,Proxy,dns-failed")
    result["validation.conf"] = "\n".join(profile) + "\n"
    return result


def build(root=ROOT, check=False):
    expected = render(root)
    output = root / "dist"
    if check:
        if not output.is_dir():
            raise ValueError("Missing dist/; run build")
        actual = {p.name for p in output.iterdir() if p.is_file()}
        if actual != set(expected):
            raise ValueError("dist/ file inventory differs; run build")
        for name, text in expected.items():
            if (output / name).read_text() != text:
                raise ValueError(f"Stale generated file: dist/{name}")
    else:
        output.mkdir(exist_ok=True)
        for name, text in expected.items():
            (output / name).write_text(text, encoding="utf-8")
    return read_json(output / "manifest.json")["counts"]


def download(url):
    is_google = url == GOOGLE_ARCHIVE
    if not is_google and not url.startswith("https://ruleset.skk.moe/List/non_ip/"):
        raise ValueError(f"Unapproved source URL: {url}")
    request = urllib.request.Request(url, headers={"User-Agent": "surge-rules-maintainer/1"})
    with urllib.request.urlopen(request, timeout=40) as response:
        prefix = "https://codeload.github.com/v2fly/domain-list-community/" if is_google else "https://ruleset.skk.moe/"
        if not response.geturl().startswith(prefix):
            raise ValueError("Unexpected upstream redirect")
        data = response.read(2_000_001)
    if not data or len(data) > 2_000_000:
        raise ValueError("Empty or oversized upstream response")
    return data


def google_dependencies(files):
    """Resolve only plain include:name edges; fail closed on new include semantics."""
    selected, visiting = {}, set()
    def visit(name):
        if not re.fullmatch(r"[a-z0-9-]+", name) or name not in files:
            raise ValueError(f"Missing/invalid Google include: {name}")
        if name in visiting:
            raise ValueError("Circular Google include")
        if name in selected:
            return
        visiting.add(name)
        selected[name] = files[name]
        for raw in files[name].splitlines():
            line = raw.split("#", 1)[0].strip()
            if line.startswith("include:"):
                if not re.fullmatch(r"include:[a-z0-9-]+", line):
                    raise ValueError(f"Unsupported Google include: {line}")
                visit(line.partition(":")[2])
        visiting.remove(name)
    visit("google")
    return dict(sorted(selected.items()))


def parse_google_bundle(data, policy):
    bundle = json.loads(data)
    if bundle.get("schema") != 1:
        raise ValueError("Unknown Google source format")
    files = google_dependencies(bundle["files"])
    if set(files) != set(bundle["files"]):
        raise ValueError("Unreferenced Google source files")
    lines, skipped = [], Counter()
    for text in files.values():
        for raw in text.splitlines():
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            value = line.split()[0]  # @cn/@ads classify domains, never select DIRECT.
            if value.startswith("include:"):
                continue
            if value.startswith("regexp:"):
                skipped["REGEXP"] += 1
                continue
            if ":" not in value:
                kind, name = "DOMAIN-SUFFIX", value
            elif value.startswith("full:"):
                kind, name = "DOMAIN", value[5:]
            elif value.startswith("domain:"):
                kind, name = "DOMAIN-SUFFIX", value[7:]
            else:
                raise ValueError(f"Unsupported Google source rule: {value}")
            # Fail rather than silently swallowing a future overly broad TLD.
            lines.append(f"{kind},{name}")
    rules, other = parse("\n".join(lines), group="google", policy=policy, upstream=True)
    skipped.update(other)
    return rules, dict(sorted(skipped.items()))


def source_snapshot(source):
    data = download(source["url"])
    if source.get("format") != "v2fly-google":
        return data
    files = {}
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        for entry in archive:
            parts = entry.name.split("/")
            if entry.isfile() and len(parts) == 3 and parts[1] == "data":
                if entry.size > 500_000:
                    raise ValueError("Oversized Google source file")
                files[parts[2]] = archive.extractfile(entry).read().decode("utf-8")
    return dump_json({"schema": 1, "files": google_dependencies(files)}).encode("utf-8")


def update(root=ROOT):
    # Stage every response and validate the whole proposed tree before changing files.
    import tempfile
    import shutil
    _, before, _ = collect(root)
    lock = read_json(root / "sources.lock.json")
    with tempfile.TemporaryDirectory() as tmp:
        staged = Path(tmp) / "rules"
        shutil.copytree(root, staged, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        for source in lock["sources"]:
            data = source_snapshot(source)
            (staged / source["snapshot"]).parent.mkdir(parents=True, exist_ok=True)
            (staged / source["snapshot"]).write_bytes(data)
            source["sha256"] = digest(data)
        (staged / "sources.lock.json").write_text(dump_json(lock))
        _, after, _ = collect(staged)
        build(staged)
        changes = []
        for group in ORDER:
            added, removed = sorted(after[group] - before[group]), sorted(before[group] - after[group])
            if added or removed:
                changes.append(f"## {group}: +{len(added)} / -{len(removed)}\n")
                for label, entries in [("Added", added), ("Removed", removed)]:
                    if entries:
                        changes.append(f"{label}:\n\n```\n" + "\n".join(",".join(x) for x in entries) + "\n```\n")
        if not changes:
            print("No effective domain-rule changes; source snapshots remain pinned.")
            return False
        report = ("# Upstream update proposal\n\n"
                  "CN additions expand direct access and require review. No automatic merge.\n\n"
                  + "\n".join(changes))
        for source in lock["sources"]:
            shutil.copyfile(staged / source["snapshot"], root / source["snapshot"])
        (root / "sources.lock.json").write_text(dump_json(lock))
        build(root)
        (root / "docs").mkdir(exist_ok=True)
        (root / "docs" / "UPSTREAM-UPDATE.md").write_text(report)
        print(report)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["build", "check", "update", "explain"])
    parser.add_argument("host", nargs="?")
    args = parser.parse_args()
    try:
        if args.command in {"build", "check"}:
            print(dump_json(build(check=args.command == "check")), end="")
        elif args.command == "update":
            update()
        else:
            if not args.host:
                parser.error("explain requires a hostname")
            _, groups, _ = collect()
            group, rule = explain(args.host, groups)
            print(f"{args.host} -> {group}: {rule}")
    except (ValueError, OSError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
