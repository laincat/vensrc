"""Prepare replay inputs under .regression in the current vensrc worktree."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path.cwd()
WORK = ROOT / ".regression"
BASE = "5be681c46cd266f3596b46545dd4d6f989c89951"
CLI = "dd6ded39844e56902d3880b1fc1c201a6d1d1fda"
PROFILES = json.loads((ROOT / "monitor/clients.json").read_bytes())["profiles"]


def baseline():
    WORK.mkdir(exist_ok=True)
    for name in ["index", "extended"]:
        data = subprocess.check_output(
            ["git", "show", f"{BASE}:subscriptions/{name}.json"]
        )
        (WORK / f"{name}.json").write_bytes(data)
        for item in json.loads(data):
            key = item["key"]
            if key in {"hot_manga", "wnacg"}:
                commit = item["url"].split("/")[-3]
                source = subprocess.check_output(
                    ["git", "show", f"{commit}:sources/{key}.js"]
                )
                (WORK / f"{key}.old.js").write_bytes(source)


def live():
    sys.path.insert(0, str(ROOT / "scripts"))
    import cloud_audit as audit

    cli = WORK / "cli"
    assert (
        subprocess.check_output(
            ["git", "-C", str(cli), "rev-parse", "HEAD"], text=True
        ).strip()
        == CLI
    )
    audit.apply_cli_patches(cli)
    audit.prepare(cli)
    items = [
        i
        for i in audit.load(ROOT / "monitor/catalog.json")["sources"]
        if i["repository"] == "laincat/vensrc"
    ]
    for item in items:
        source = ROOT / "sources" / (item["key"] + ".js")
        assert hashlib.sha256(source.read_bytes()).hexdigest() == item["sha256"]
    for name, profile in PROFILES.items():
        checkout = next((WORK / name).glob("V*"))
        for file, digest in profile["files"].items():
            data = (checkout / file).read_bytes()
            assert hashlib.sha256(data).hexdigest() == digest
            dest = cli / "client-profiles" / name / file
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        dest = WORK / (name + "-cli")
        dest.mkdir()
        audit.save(
            dest / "index.json",
            [
                {
                    "key": i["key"],
                    "fileName": str(ROOT / "sources" / (i["key"] + ".js")),
                }
                for i in items
            ],
        )
        audit.save(
            dest / "config.json",
            {
                "version": 1,
                "configPaths": [str(dest / "index.json")],
                "output": str(dest / "reports"),
                "defaults": audit.execution_policy(items[0]),
                "sources": {
                    i["key"]: {"inputs": i["sample"], "settings": i.get("settings", {})}
                    for i in items
                },
            },
        )
        env = {
            k: os.environ[k]
            for k in ["SystemRoot", "PATH", "ComSpec"]
            if k in os.environ
        }
        env.update(
            VENERA_CLIENT_PROFILE=name,
            VENERA_RUNTIME_DATA_DIR=str(dest / "runtime"),
            TEMP=str(dest),
            TMP=str(dest),
            USERPROFILE=str(dest),
            APPDATA=str(dest),
            LOCALAPPDATA=str(dest),
        )
        subprocess.run(
            [
                shutil.which("node"),
                str(cli / "bin/venera-patrol.js"),
                "check-all",
                "--config",
                str(dest / "config.json"),
            ],
            cwd=cli,
            env=env,
            check=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live",
        action="store_true",
        help="apply adapters to a fresh pinned CLI and run the fixed samples",
    )
    args = parser.parse_args()
    baseline()
    if args.live:
        live()
