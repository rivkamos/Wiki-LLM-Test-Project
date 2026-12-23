import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx
from openai import OpenAI

import wiki


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.sources = {"raw/roof/a.md": "תיקון גג", "raw/meetings/b.md": "גג ומעלית"}
        self.roof = {"id": "roof", "title": "גג", "sources": list(self.sources)}
        self.status = "completed"
        self.topics = [self.roof]

    def respond(self, request):
        self.payload = json.loads(request.content)
        output = {"type": "output_text", "text": json.dumps({"topics": self.topics}), "annotations": []}
        return httpx.Response(200, json={
            "id": "resp_test", "object": "response", "status": self.status,
            "output": [{"type": "message", "id": "msg_test", "role": "assistant",
                        "status": self.status, "content": [output]}],
        })

    def discover(self):
        transport = httpx.MockTransport(self.respond)
        with OpenAI(api_key="test", http_client=httpx.Client(transport=transport)) as client:
            with patch("wiki.OpenAI", return_value=client), patch.dict(os.environ, WIKI_MODEL="test"):
                return wiki.discover_topics(self.sources, {"roof": "גג"})

    def test_shared_source_and_existing_context(self):
        self.topics.append({"id": "elevator", "title": "מעלית", "sources": ["raw/meetings/b.md"]})
        topics = self.discover()
        self.assertEqual(len(topics), 2)
        self.assertEqual(topics["roof"][1], list(self.sources))
        self.assertEqual(json.loads(self.payload["input"])["existing_categories"], {"roof": "גג"})
        self.assertTrue(self.payload["text"]["format"]["strict"])

    def test_unknown_source_rejected(self):
        self.roof["sources"].append("raw/missing.md")
        with self.assertRaises(SystemExit):
            self.discover()

    def test_missing_source_rejected(self):
        self.roof["sources"].pop()
        with self.assertRaises(SystemExit):
            self.discover()

    def test_invalid_slug_rejected(self):
        self.roof["id"] = "../evil"
        with self.assertRaises(SystemExit):
            self.discover()

    def test_duplicate_slug_rejected(self):
        self.topics.append(self.roof)
        with self.assertRaises(SystemExit):
            self.discover()

    def test_incomplete_response_rejected(self):
        self.status = "incomplete"
        with self.assertRaises(SystemExit):
            self.discover()

    def test_build_preserves_metadata_and_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, text in self.sources.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            (root / "AGENTS.md").write_text("הנחיות", encoding="utf-8")
            page = root / "wiki/roof/overview.md"
            page.parent.mkdir(parents=True)
            page.write_text("---\ncustom: ערך\n---\n", encoding="utf-8")
            with patch.multiple(wiki, ROOT=root, RAW=root / "raw", WIKI=root / "wiki"), \
                    patch("wiki.discover_topics", return_value=self.discover()), \
                    patch("wiki.ask_model", return_value="# מצב הגג"):
                wiki.build()
                self.assertEqual(wiki.indexed_topics(), ["roof"])
                self.assertEqual(wiki.read_metadata(wiki.WIKI / "index.md")["okf_version"], "0.3")
                metadata = wiki.read_metadata(page)
                self.assertEqual(metadata["custom"], "ערך")
                self.assertEqual(metadata["title"], "גג")
                self.assertEqual(len(metadata["sources"]), 2)


if __name__ == "__main__":
    unittest.main()
