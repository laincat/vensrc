"""Pin six reviewed link callbacks; compare digest-verified source as text only."""

import csv
import io
import json
import re
import subprocess
import sys

from decision_2ee17a5 import ROOT, keyed, load, verified

OUTPUT = ROOT / "reports/DECISIONS_2EE17A5_LINK_PINS.csv"
# Exact, previously inspected donor bytes bound the isolated pure callback below.
CASES = {
    "xkcd": (
        "c3d3c183e9ce9c8893791710a4e55cd72c2fc2cca7788b35d592e7274b6a7269",
        "https://xkcd.tw/3314/?ref=reader",
    ),
    "namicomi": (
        "33d61a5ad8a096741fbc71ab121e71afba71f3b7227cf7dd5450181a02adc329",
        "https://namicomi.com/zh/title/73hLs8EN",
    ),
    "mikagogo": (
        "f7f9d5a98833949f086a342a1e35a69c194ae7cf69afec932e4845c4afaa647d",
        "https://mikagogo.com/8506/",
    ),
    "terrahistoricus": (
        "31c892dc52d96abd51fb374979ad94993baafe10e91896a64f3b53d013e975be",
        "https://comic.hypergryph.com/terra-historicus/comic/3114",
    ),
    "toomics": (
        "717c23554644f65a2986b298931779b8cdad21715fd9bd74f7e6f80d36ef2082",
        "https://global.toomics.com/tc/webtoon/episode/toon/8272",
    ),
    "zazhimi": (
        "ec3bcc1ddc55d98e3094055f2a5989532f606477d8adfd28bd881f35a98fab7a",
        "https://www.zazhimi.com/shishangzazhi/26613.html",
    ),
}
HARNESS = """
const [url, expected] = process.argv.slice(2);
const root = new URL(url).origin;
const wrongHost = url.replace(new URL(url).hostname, 'unrelated.example');
const check = (test, message) => { if (!test) throw Error(message); };
check(link.domains.includes(new URL(url).hostname), 'declared domain');
check(link.linkToId(url) === expected, 'work ID');
check(new RegExp(idMatch).test(expected), 'ID validation');
check(link.linkToId(root + '/about') === null, 'non-work path');
check(!link.domains.includes(new URL(wrongHost).hostname), 'unrelated domain');
console.log(JSON.stringify({domains: link.domains, rawWrongHost: link.linkToId(wrongHost)}));
"""


def main():
    lock = keyed(load("data/sources.lock.json"))
    trials = load("data/candidate-results.json")["results"]
    rows = []
    for key, (digest, url) in CASES.items():
        base = lock[key]
        pin = f"https://raw.githubusercontent.com/LX7kM9/venera-configs/dbdbb6c9b3b5f626971610da763eb0775aa609c2/{key}.js"
        text = verified(pin, digest)
        trial = trials[digest]
        assert verified(trial["url"], digest) == text
        selected = verified(base["url"], base["sha256"])
        for source in (selected, text):
            assert "SPDX-License-Identifier: Apache-2.0" in source[:1500]
            assert "Keiyoushi" in source[:1500]
        assert "linkToId" not in selected
        pattern = r'\n        link: (\{\n            domains:.*?\n        \}),\n        idMatch: ("[^"\n]+"),'
        link, matcher = re.findall(pattern, text, re.S)[0]
        harness = f"const link = {link};\nconst idMatch = {matcher};\n" + HARNESS
        work_id = base["sample"]["comicId"]
        result = json.loads(
            subprocess.check_output(["node", "-", url, work_id], input=harness.encode())
        )
        vx = trial["profiles"]["venerax"]
        assert vx["core"] and trial["key"] == key
        rows.append(
            dict(
                key=key,
                name=base["name"],
                disposition="independent review-only pin",
                base_url=base["url"],
                base_sha256=base["sha256"],
                donor_url=pin,
                donor_sha256=digest,
                license="Apache-2.0 SPDX in both files; Keiyoushi attribution",
                test_url=url,
                actual_work_id=work_id,
                non_work_path="/about -> null",
                declared_domains=", ".join(result["domains"]),
                wrong_host_raw_result=result["rawWrongHost"] or "null",
                wrong_host_in_domains=False,
                trial_pin=trial["url"],
                trial_run=trial["runUrl"],
                trial_checked=trial["checkedAt"],
                trial_x_core=vx["core"],
                trial_x_full=vx["status"],
                trial_outcome=trial["outcome"],
            )
        )
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    data = stream.getvalue().encode()
    if "--check" in sys.argv:
        assert OUTPUT.read_bytes() == data
    else:
        OUTPUT.write_bytes(data)
    print(
        "Six digest-pinned isolated callbacks passed, including work ID, idMatch, non-work path and domain declaration checks."
    )


if __name__ == "__main__":
    main()
