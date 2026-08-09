import json
import os
import unittest
from unittest.mock import patch

from tools import fetch_open_issues, normalize_issues, parse_repository


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def read(self):
        return json.dumps(self.payload).encode("utf-8")


class ToolsTests(unittest.TestCase):
    def test_parses_repository_slug_and_url(self):
        self.assertEqual(("openai", "openai-python"), parse_repository("openai/openai-python"))
        self.assertEqual(
            ("openai", "openai-python"),
            parse_repository("https://github.com/openai/openai-python.git/"),
        )

    def test_rejects_malformed_repository_input(self):
        for value in ("openai", "https://example.com/openai/repo", "owner/repo/extra", "owner name/repo"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    parse_repository(value)

    def test_normalizes_issues_and_filters_pull_requests(self):
        payload = [
            {
                "number": 7,
                "title": "Improve setup guide",
                "body": "x" * 700,
                "labels": [{"name": "good first issue"}],
                "html_url": "https://github.com/acme/demo/issues/7",
            },
            {"number": 8, "title": "A pull request", "pull_request": {}},
        ]

        issues = normalize_issues(payload)

        self.assertEqual(1, len(issues))
        self.assertEqual(500, len(issues[0]["body"]))
        self.assertEqual(["good first issue"], issues[0]["labels"])

    def test_fetches_with_read_only_headers_and_optional_token(self):
        captured = {}

        def opener(request, timeout):
            captured["url"] = request.full_url
            captured["headers"] = dict(request.header_items())
            captured["timeout"] = timeout
            return FakeResponse([{"number": 1, "title": "Docs", "labels": []}])

        with patch.dict(os.environ, {"GITHUB_TOKEN": "test-token"}):
            result = fetch_open_issues("acme", "demo", opener=opener, timeout=3)

        self.assertEqual("acme/demo", result["repository"])
        self.assertEqual(1, result["count"])
        self.assertIn("state=open", captured["url"])
        self.assertEqual("Bearer test-token", captured["headers"]["Authorization"])
        self.assertEqual(3, captured["timeout"])


if __name__ == "__main__":
    unittest.main()
