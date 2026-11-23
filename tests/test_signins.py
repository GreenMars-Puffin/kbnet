"""Parser for `claude mcp list`. Run: python3 -m unittest discover -s tests"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kbnetlib import signins  # noqa: E402

SAMPLE = """Checking MCP server health…

claude.ai Claude Docs: https://example.invalid/mcp - \u2714 Connected
claude.ai Typefully - Social Media Scheduler: https://example.invalid/a - \u2714 Connected
claude.ai Company wiki (kb): https://example.invalid/b - ! Needs authentication
codex: /Users/x/.local/bin/codex mcp-server - \u2714 Connected
margo: https://example.invalid/mcp (HTTP) - ! Needs authentication
local-thing: node /tmp/server.js - \u2717 Failed to connect
"""


class Parse(unittest.TestCase):
    def test_states_and_names(self):
        r = signins.parse(SAMPLE)
        self.assertEqual(r["ok"], 3)
        self.assertEqual(r["needs_signin"], ["claude.ai Company wiki (kb)", "margo"])
        self.assertEqual(r["failed"], ["local-thing"])

    def test_no_urls_or_commands_leak(self):
        r = signins.parse(SAMPLE)
        text = repr(r)
        self.assertNotIn("http", text)
        self.assertNotIn("/Users", text)

    def test_empty_output(self):
        self.assertEqual(signins.parse(""), {"ok": 0, "needs_signin": [], "failed": []})


if __name__ == "__main__":
    unittest.main()
