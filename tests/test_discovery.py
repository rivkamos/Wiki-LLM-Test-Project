import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import wiki


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.sources = {
            "raw/roof/a.md": "תיקון גג",
            "raw/meetings/b.md": "ישיבה על גג ומעלית",
        }

    @patch("wiki.ask_model")
    def test_discovers_categories_with_shared_source(self, mock_model):
        mock_model.return_value = json.dumps({"categories": [
            {"slug": "roof", "title": "גג", "sources": list(self.sources)},
            {"slug": "elevator", "title": "מעלית", "sources": ["raw/meetings/b.md"]},
        ]})
        topics = wiki.discover_topics(self.sources)
        self.assertEqual(len(topics), 2)
        self.assertEqual(len(topics["roof"]["sources"]), 2)

    @patch("wiki.ask_model")
    def test_rejects_unknown_path(self, mock_model):
        mock_model.return_value = json.dumps({"categories": [
            {"slug": "roof", "title": "גג", "sources": ["raw/missing.md"]}
        ]})
        with self.assertRaises(ValueError):
            wiki.discover_topics(self.sources)

    @patch("wiki.ask_model")
    def test_rejects_uncovered_sources(self, mock_model):
        mock_model.return_value = json.dumps({"categories": [
            {"slug": "roof", "title": "גג", "sources": ["raw/roof/a.md"]}
        ]})
        with self.assertRaises(ValueError):
            wiki.discover_topics(self.sources)

    @patch("wiki.ask_model")
    def test_rejects_invalid_slug(self, mock_model):
        mock_model.return_value = json.dumps({"categories": [
            {"slug": "../evil", "title": "לא חוקי", "sources": list(self.sources)}
        ]})
        with self.assertRaises(ValueError):
            wiki.discover_topics(self.sources)


if __name__ == "__main__":
    unittest.main()
