import unittest

import cloud_audit as audit


def item(key, data):
    return {"key": key, "url": f"https://raw.githubusercontent.com/o/r/{'a' * 40}/{key}.js",
            "id": audit.sha(data), "sha256": audit.sha(data)}


class VerifySourcesTests(unittest.TestCase):
    def test_matching_bytes_pass(self):
        catalog = {"sources": [item("ok", b"one"), item("also", b"two")]}
        ok, bad = audit.verify_sources(catalog, fetch=lambda url: b"one" if "ok" in url else b"two")
        self.assertEqual((ok, bad), (2, []))

    def test_hash_mismatch_is_reported_with_key_and_url(self):
        catalog = {"sources": [item("bad", b"expected")]}
        ok, bad = audit.verify_sources(catalog, fetch=lambda url: b"other")
        self.assertEqual(ok, 0)
        self.assertEqual(bad[0]["key"], "bad")
        self.assertIn("字节哈希不符", bad[0]["reason"])
        self.assertTrue(bad[0]["url"].startswith("https://raw.githubusercontent.com/"))

    def test_http_error_is_reported_not_raised(self):
        catalog = {"sources": [item("gone", b"x")]}

        def fetch(url):
            raise ValueError("HTTP Error 404: Not Found")

        ok, bad = audit.verify_sources(catalog, fetch=fetch)
        self.assertEqual(ok, 0)
        self.assertIn("404", bad[0]["reason"])

    def test_same_build_is_fetched_once(self):
        shared = item("dup", b"same")
        calls = []

        def fetch(url):
            calls.append(url)
            return b"same"

        audit.verify_sources({"sources": [shared, dict(shared)]}, fetch=fetch)
        self.assertEqual(len(calls), 1)


if __name__ == "__main__":
    unittest.main()
