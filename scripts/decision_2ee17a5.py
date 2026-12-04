"""Rebuild the exact-revision decision ledger. --probe verifies public inputs as inert bytes."""

import argparse
import csv
import difflib
import hashlib
import io
import json
import re
import subprocess
import unicodedata
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIN = "2ee17a50966479955b460404691db8f9bc1f2473"
OUTPUT = ROOT / "reports/DECISIONS_2EE17A5_KEYS.csv"


def blob(path, ref=PIN):
    return subprocess.check_output(["git", "show", f"{ref}:{path}"], cwd=ROOT)


def load(path, ref=PIN):
    return json.loads(blob(path, ref))


def table(path):
    return list(csv.DictReader(io.StringIO(blob(path).decode("utf-8-sig"))))


def keyed(rows, field="key"):
    result = {row[field]: row for row in rows}
    assert len(result) == len(rows)
    return result


def norm(text):
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", text).casefold())


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "vensrc-decision-review"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.read()


def verified(url, digest):
    data = fetch(url)
    assert hashlib.sha256(data).hexdigest() == digest, url
    return data.decode("utf-8-sig")


def subscriptions(ref, channels):
    rows = []
    for ch in channels:
        filename = "index" if ch == "main" else ch
        rows.extend(
            dict(row, channel=ch) for row in load(f"subscriptions/{filename}.json", ref)
        )
    return keyed(rows)


REGION = {
    "copy_manga_multi_accounts": "CDN 0 overseas / 1 mainland; account-specific shelves",
    "copy_web_routes": "copy4000/mangacopy routes; region filter 0 Japan / 1 Korea / 2 West (catalog origin)",
    "jm": "API and image shunt selection; shunt numbers can resolve to duplicate hosts",
    "jmx": "ordered API domain pool; persisted image shunt mapping",
    "ManHuaGui": "area tag describes work origin",
    "webtoons_zh_hant": "Traditional Chinese catalog; title_no and relative locale path",
    "namicomi": "zh-hant and zh-hans lists",
    "toomics": "Traditional Chinese catalog",
    "lanraragi": "self-hosted; availability is instance-specific",
    "zazhimi": ".net reader/API; donor import declares .com hosts",
}
GAINS = {
    "bh3": "book/chapter share-link import (existing reviewed fixture)",
    "xkcd": "numeric strip link import",
    "namicomi": "title link import; accepts bare chapter IDs and changes allowed lengths",
    "mikagogo": "gallery link import; share/OG/anchor fallback needs proof of page identity",
    "terrahistoricus": "topic-qualified work link; bounded retry and timestamp rendering",
    "toomics": "toon path/query link import",
    "zazhimi": "legacy .com share-link import; .net base needs alias validation",
    "cxc": "older 1.0.3; MIT text alone does not establish adapter-wide permission",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--probe", action="store_true")
    args = parser.parse_args()
    channels = ["main", "extended", "mods"]
    current = subscriptions(PIN, channels)
    production = subscriptions("5be681c", channels[:2])
    preview = subscriptions("c6dd461", channels)
    before_copy = subscriptions("ae6badf", channels)
    lock = keyed(load("data/sources.lock.json"))
    updates = load("data/source-update-review.json")
    prior = keyed(updates["rows"])
    patrol = keyed(load("data/client-results.json")["records"], "id")
    coverage = keyed(table("data/popularity/coverage.csv"))
    sites = keyed(table("data/popularity/sites.csv"))
    months = {(r["site"], r["month"]): r for r in table("data/popularity/monthly.csv")}
    inventory = [
        json.loads(line)
        for line in blob("data/site-build-inventory.jsonl").splitlines()
    ]
    adapters = keyed(
        [
            json.loads(line)
            for line in blob("data/site-adapter-evidence.jsonl").splitlines()
        ],
        "id",
    )
    by_hash = keyed(inventory, "id")
    assert len(inventory) == 881 and len(patrol) == 244
    assert set(prior) == set(production) == set(preview) and set(lock) == set(current)
    assert Counter(x["channel"] for x in current.values()) == dict(
        main=27, extended=65, mods=2
    )
    assert set(current) - set(preview) == {"lcmhx"}
    assert set(preview) - set(current) == {
        "dingmanhua",
        "cycomic",
        "yemancomic",
        "guixiu_pic",
        "manhua178",
    }
    common = current.keys() & production.keys()
    fields = lambda a, b: {k for k in a.keys() | b.keys() if a.get(k) != b.get(k)}
    assert Counter(
        tuple(sorted(fields(current[k], production[k]) - {"channel"})) for k in common
    ) == {(): 91, ("description", "name", "url", "version"): 2}
    assert {
        k: fields(current[k], before_copy[k])
        for k in current
        if current[k] != before_copy[k]
    } == {"wnacg": {"description"}, "hot_manga": {"description"}}
    assert set(current) == set(before_copy)
    ledger = []
    for k, item in sorted(
        current.items(), key=lambda pair: (channels.index(pair[1]["channel"]), pair[0])
    ):
        selected = lock[k]
        assert all(
            item[f] == selected[f]
            for f in item
            if f != "description" or item["channel"] != "mods"
        )
        digest = selected["sha256"]
        record = patrol[digest]
        source = record["source"]
        assert (
            source["key"] == k
            and source["sourceSha256"] == digest
            and record["runtimeProfile"] == "venerax"
        )
        stages = {s["path"]: s for s in source["stages"]}
        passed = {
            s["path"]
            for s in source["stages"]
            if s["status"] in ("passed", "recovered")
        }
        entries = sorted(
            p
            for p in passed
            if p.startswith(("search.", "explore[", "categoryComics.")) and ".load" in p
        )
        assert (
            entries
            and {
                "source.load",
                "comic.loadInfo",
                "comic.loadEp",
                "image.download",
                "image.decode",
            }
            <= passed
        )
        if item["channel"] == "mods":
            continue
        site = sites[k]["site"]
        cv = coverage[k]
        inv = by_hash[digest]
        related = set()
        for other in inventory:
            same_site = set(other["sites"]) & (set(inv["sites"]) | {site})
            same_map = any(
                sites.get(key, {}).get("site") == site != "-" for key in other["keys"]
            )
            near = any(
                len(short) >= 3 and short in long
                for name in other["names"]
                for short, long in [sorted((norm(name), norm(item["name"])), key=len)]
            )
            if (
                same_map
                or same_site
                or near
                or any(key.casefold() == k.casefold() for key in other["keys"])
            ):
                related.update(other["keys"])
        if k in ("copy_manga_multi_accounts", "copy_web_routes"):
            related.update(
                ("source_61_acb91b", "copy_manga", "mangacopy", "personal_copy")
            )

        def stage(path):
            s = stages.get(path, {})
            parts = [
                s.get("status", "absent"),
                s.get("category", ""),
                s.get("reason", "") if path == "search.load" else "",
            ]
            output = s.get("output", {})
            parts.extend(
                f"{field}={n}" for field, n in output.get("counts", {}).items()
            )
            if "length" in output:
                parts.append(f"length={output['length']}")
            return " ".join(str(p) for p in parts if p)

        def rank(month):
            row = months.get((site, month), {})
            return (
                " / ".join(
                    row.get(f) or "—"
                    for f in ["rank", "cruxBucket", "visits", "semrushStatus"]
                )
                + " → "
                + cv[month]
            )

        u = prior.get(k)
        sample = record["sample"]
        assert cv["qualified"] == ("1" if item["channel"] == "main" else "0")
        if u:
            assert u["pinSha256"] == digest
        settings = REGION.get(k, sites[k]["note"] or "one runner route")
        hosts = sorted({host for _, host, _ in adapters[digest]["fields"]})
        ledger.append(
            dict(
                key=k,
                name=item["name"],
                decision="keep " + item["channel"],
                reason=f"{cv['2026-09']}/{cv['2026-10']}; sampled entry and body decode passed",
                production=production.get(k, {}).get("channel", "absent"),
                preview=preview.get(k, {}).get("channel", "absent"),
                version=item["version"],
                source=item["url"],
                sha256=digest,
                rank_site=site,
                September=rank("2026-09"),
                October=rank("2026-10"),
                full_status=source["status"],
                core="passed",
                keyword=record["inputs"].get("keyword", ""),
                comic_id=sample.get("comicId", ""),
                episode_id=sample.get("epId", ""),
                search=", ".join(
                    p + " " + stage(p) for p in stages if p.startswith("search.load")
                )
                or "absent",
                entry_passed=", ".join(entries),
                detail=stage("comic.loadInfo"),
                episode=stage("comic.loadEp"),
                image_download=stage("image.download"),
                decode=stage("image.decode"),
                other_failures="; ".join(
                    dict.fromkeys(
                        f"{s['path']} {s.get('category', '')}"
                        for s in source["stages"]
                        if s["status"] == "failed"
                        and not s["path"].startswith("search.load")
                    )
                ),
                skipped=sum(s["status"] == "skipped" for s in source["stages"]),
                reading_sites=", ".join(record["readingSites"]) or "unreported",
                static_endpoint_literals=", ".join(hosts) or "unreported",
                region_scope=settings + "; no regional comparison",
                same_key_other_digests=sum(
                    k in o["keys"] and o["id"] != digest for o in inventory
                ),
                related_key_leads=", ".join(sorted(related - {k})) or "none mapped",
                identity_risk="preserve source key + stored comic/episode IDs; alternative mapping unverified"
                if related - {k}
                else "preserve stored IDs; no alternate key established",
                upstream_status=u["status"]
                if u
                else "identical (direct supplemental probe)",
                upstream_url="https://raw.githubusercontent.com/"
                + updates["repositories"][u["repository"]]["canonicalRepository"]
                + "/"
                + u["headRef"]
                + "/"
                + u["headPath"]
                if u
                else item["url"],
                upstream_sha256=u["headSha256"] if u else digest,
                upstream_version=u["headVersion"] if u else item["version"],
                implementation_action="hold " + u["changeClass"]
                if u and u["status"] != "identical"
                else "retain pin",
                complementary_review=GAINS.get(k, ""),
            )
        )
    assert len(ledger) == 92 and Counter(x["full_status"] for x in ledger) == dict(
        passed=24, partial=15, failed=53
    )
    assert (
        sum(
            any("passed" in part for part in row["search"].split(", "))
            for row in ledger
        )
        == 52
    )
    assert Counter((row["production"], row["decision"]) for row in ledger) == {
        ("main", "keep main"): 6,
        ("extended", "keep main"): 21,
        ("main", "keep extended"): 16,
        ("extended", "keep extended"): 48,
        ("absent", "keep extended"): 1,
    }
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=ledger[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(ledger)
    data = stream.getvalue().encode()
    if args.check:
        assert OUTPUT.read_bytes() == data
    else:
        OUTPUT.write_bytes(data)
    if args.probe:
        api = "https://api.github.com/repos/coldnighten/venera-configs"
        branch = json.loads(fetch(api))["default_branch"]
        head = json.loads(fetch(f"{api}/commits/{branch}"))["sha"]
        row = lock["lcmhx"]
        assert (
            branch == "main"
            and head in row["url"]
            and json.loads(fetch(api + "/releases?per_page=1")) == []
        )
        text = verified(row["url"], row["sha256"])
        assert re.search(r'key\s*=\s*"lcmhx"', text) and re.search(
            r'version\s*=\s*"1\.0\.1"', text
        )
        feed = verified(
            row["url"].rsplit("/", 1)[0] + "/index.json",
            "1b5b58c22a0a9b026a4c5dbe6ad07726d5fb75da6c52446922e99a867b1d2e2e",
        )
        matches = [entry for entry in json.loads(feed) if entry["key"] == "lcmhx"]
        assert [(entry["fileName"], entry["version"]) for entry in matches] == [
            ("lcmh.js", "1.0.1")
        ]
        found = set()
        for o in inventory:
            for key in set(o["keys"]) & lock.keys():
                if (
                    "pending" not in o["current"]
                    or not adapters[o["id"]]["licenseMarker"]
                ):
                    continue
                base = verified(lock[key]["url"], lock[key]["sha256"])
                url = next(iter(o["locations"]))
                donor = verified(url, o["id"])
                if key != "cxc":
                    for text in (base, donor):
                        assert (
                            "SPDX-License-Identifier: Apache-2.0" in text
                            and "Keiyoushi" in text[:1500]
                        )
                    assert "linkToId" in donor and "linkToId" not in base
                print(key, url, o["id"], GAINS[key])
                print(
                    "\n".join(
                        difflib.unified_diff(base.splitlines(), donor.splitlines(), n=0)
                    )
                )
                found.add(key)
        assert found == GAINS.keys()
    print(
        "Verified 27 main + 65 extended + 2 MOD. All 94 core passes; 53/92 full reports failed."
    )


if __name__ == "__main__":
    main()
