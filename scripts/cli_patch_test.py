import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import cloud_audit as audit

# 上游 src/validate.js 里与 maxPage 校验相关的片段，逐字来自 Gandum2077/venera-patrol-cli。
STRICT = '''    assert(
      c &&
        validId(c.id) &&
        typeof c.title === "string" &&
        c.title.trim() &&
        typeof c.cover === "string" &&
        c.cover.length,
      "Comic requires valid id, title and cover",
    );
  if (result?.maxPage !== undefined)
    assert(
      Number.isInteger(result.maxPage) && result.maxPage >= 0,
      "maxPage must be a nonnegative integer",
    );
  if (result?.next != null)
    assert(typeof result.next === "string", "next must be a string or null");
  return comics;
}
'''

RELAXED = STRICT.replace(
    "  if (result?.maxPage !== undefined)",
    "  if (result?.maxPage != null)")

PATCH = "patches/venera-patrol-cli-maxpage-null.patch"


PAGINATION_PATCH = "patches/venera-patrol-cli-maxpage-pagination.patch"
PAGINATION_STRICT = '''      // A cursor source with no next cursor or a known final page is complete.
      if (
        (token && !next) ||
        (first.maxPage !== undefined && page > first.maxPage) ||
        previous.length === 0
      )
        break;
'''
PAGINATION_RELAXED = PAGINATION_STRICT.replace(
    "first.maxPage !== undefined", "first.maxPage != null")


class CliPatchTests(unittest.TestCase):
    def fixture(self, code):
        directory = Path(tempfile.mkdtemp(prefix="cli-patch-"))
        self.addCleanup(shutil.rmtree, directory, True)
        (directory / "src").mkdir()
        (directory / "src/validate.js").write_text(code, encoding="utf-8", newline="\n")
        (directory / "patches").mkdir()
        shutil.copyfile(audit.ROOT / PATCH, directory / PATCH)
        subprocess.run(["git", "init", "-q"], cwd=directory, check=True)
        return directory

    def test_patch_relaxes_max_page_and_is_recorded_with_its_hash(self):
        directory = self.fixture(STRICT)
        max_page = tuple(e for e in audit.CLI_PATCHES if e["target"] == "src/validate.js")
        with patch.object(audit, "ROOT", directory), \
                patch.object(audit, "CLI_PATCHES", max_page):
            applied = audit.apply_cli_patches(directory)
        self.assertEqual(len(applied), 1)
        record = applied[0]
        self.assertEqual((record["file"], record["target"], record["status"]),
                         (PATCH, "src/validate.js", "applied"))
        self.assertEqual(record["sha256"], audit.sha((directory / PATCH).read_bytes()))
        code = (directory / "src/validate.js").read_text(encoding="utf-8")
        self.assertIn("if (result?.maxPage != null)", code)
        self.assertNotIn("if (result?.maxPage !== undefined)", code)
        # 其余校验必须原样保留：仍然拒绝字符串、NaN 和负数。
        self.assertIn("Number.isInteger(result.maxPage) && result.maxPage >= 0", code)
        self.assertIn('"maxPage must be a nonnegative integer"', code)

    def test_upstream_already_relaxed_is_not_patched_again(self):
        directory = self.fixture(RELAXED)
        max_page = tuple(e for e in audit.CLI_PATCHES if e["target"] == "src/validate.js")
        with patch.object(audit, "ROOT", directory), \
                patch.object(audit, "CLI_PATCHES", max_page):
            applied = audit.apply_cli_patches(directory)
        self.assertEqual(applied[0]["status"], "upstream")
        self.assertEqual((directory / "src/validate.js").read_text(encoding="utf-8"), RELAXED)

    def test_unknown_upstream_shape_stops_instead_of_silently_skipping(self):
        directory = self.fixture("export function comicList() { return []; }\n")
        max_page = tuple(e for e in audit.CLI_PATCHES if e["target"] == "src/validate.js")
        with patch.object(audit, "ROOT", directory), \
                patch.object(audit, "CLI_PATCHES", max_page):
            with self.assertRaisesRegex(ValueError, "需要人工复核"):
                audit.apply_cli_patches(directory)

    def test_null_pagination_has_an_independent_upstream_guard(self):
        # The validator and the loop may be fixed independently by upstream.
        entries = tuple(e for e in audit.CLI_PATCHES if e["file"] in (PATCH, PAGINATION_PATCH))
        self.assertEqual(len(entries), 2)
        for validator, loop, expected in (
                (STRICT, PAGINATION_STRICT, ["applied", "applied"]),
                (RELAXED, PAGINATION_STRICT, ["upstream", "applied"]),
                (STRICT, PAGINATION_RELAXED, ["applied", "upstream"]),
                (RELAXED, PAGINATION_RELAXED, ["upstream", "upstream"])):
            with self.subTest(expected=expected):
                directory = self.fixture(validator)
                (directory / "src/engine.js").write_text(loop, encoding="utf-8")
                shutil.copyfile(audit.ROOT / PAGINATION_PATCH, directory / PAGINATION_PATCH)
                with patch.object(audit, "ROOT", directory), patch.object(audit, "CLI_PATCHES", entries):
                    records = audit.apply_cli_patches(directory)
                self.assertEqual([r["status"] for r in records], expected)
                self.assertIn("if (result?.maxPage != null)", (directory / "src/validate.js").read_text())
                self.assertEqual((directory / "src/engine.js").read_text(), PAGINATION_RELAXED)

    def test_unknown_pagination_loop_fails_closed(self):
        directory = self.fixture(RELAXED)
        (directory / "src/engine.js").write_text("export function unrelated() {}\n", encoding="utf-8")
        shutil.copyfile(audit.ROOT / PAGINATION_PATCH, directory / PAGINATION_PATCH)
        entries = tuple(e for e in audit.CLI_PATCHES if e["file"] == PAGINATION_PATCH)
        with patch.object(audit, "ROOT", directory), patch.object(audit, "CLI_PATCHES", entries):
            with self.assertRaisesRegex(ValueError, "需要人工复核"):
                audit.apply_cli_patches(directory)

    def test_image_tag_changes_only_when_a_patch_is_actually_applied(self):
        commit = "a" * 40
        self.assertEqual(audit.cli_image_tag(commit, []), f"venera-patrol:{commit}")
        self.assertEqual(audit.cli_image_tag(commit, [{"sha256": "b" * 64, "status": "upstream"}]),
                         f"venera-patrol:{commit}")
        applied = audit.cli_image_tag(commit, [{"sha256": "b" * 64, "status": "applied"}])
        self.assertRegex(applied, rf"^venera-patrol:{commit}-p[0-9a-f]{{8}}$")
        self.assertNotEqual(applied, audit.cli_image_tag(commit, [{"sha256": "c" * 64, "status": "applied"}]))

    def test_every_declared_patch_exists_and_is_a_clean_diff(self):
        for entry in audit.CLI_PATCHES:
            path = audit.ROOT / entry["file"]
            self.assertTrue(path.exists(), entry["file"])
            data = path.read_text(encoding="utf-8")
            self.assertTrue(data.startswith("diff --git "), entry["file"])
            self.assertNotIn(entry["provides"], data.split("@@")[0])
            self.assertIn("--- a/", data)
            self.assertIn("+++ b/" + entry["target"], data)


if __name__ == "__main__":
    unittest.main()
