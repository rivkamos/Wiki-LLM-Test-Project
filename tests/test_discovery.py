import json
import unittest
from unittest.mock import patch

import wiki


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.sources = {
            "raw/roof/a.md": "תיקון גג",
            "raw/meetings/b.md": "ישיבה על גג ומעלית",
        }

    @patch("wiki.ask_model")
    def test_shared_source_and_existing_context(self, mock_model):
        mock_model.return_value = json.dumps([
            {"id": "roof", "title": "גג", "sources": list(self.sources)},
            {"id": "elevator", "title": "מעלית", "sources": ["raw/meetings/b.md"]},
        ])
        topics = wiki.discover_topics(self.sources, {"roof": "גג"})
        self.assertEqual(len(topics), 2)
        self.assertEqual(topics["roof"][1], list(self.sources))
        self.assertEqual(mock_model.call_args.args[1]["existing_categories"], {"roof": "גג"})

    @patch("wiki.ask_model")
    def test_unknown_source_rejected(self, mock_model):
        mock_model.return_value = json.dumps([
            {"id": "roof", "title": "גג", "sources": ["raw/missing.md"]}
        ])
        with self.assertRaises(SystemExit):
            wiki.discover_topics(self.sources, {})

    @patch("wiki.ask_model")
    def test_missing_source_rejected(self, mock_model):
        mock_model.return_value = json.dumps([
            {"id": "roof", "title": "גג", "sources": ["raw/roof/a.md"]}
        ])
        with self.assertRaises(SystemExit):
            wiki.discover_topics(self.sources, {})

    @patch("wiki.ask_model")
    def test_invalid_slug_rejected(self, mock_model):
        mock_model.return_value = json.dumps([
            {"id": "../evil", "title": "לא חוקי", "sources": list(self.sources)}
        ])
        with self.assertRaises(SystemExit):
            wiki.discover_topics(self.sources, {})


if __name__ == "__main__":
    unittest.main()
