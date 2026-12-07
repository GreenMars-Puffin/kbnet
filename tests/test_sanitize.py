"""Personal-box strip: every shape that renders inside a box must stay home.

Run: python3 -m unittest tests/test_sanitize.py
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from kbnetlib.sanitize import strip_personal_callouts as strip  # noqa: E402

SECRET = "SECRET"


class StripPersonal(unittest.TestCase):
    def check(self, text, keep, removed=1):
        out, n = strip(text)
        self.assertNotIn(SECRET, out)
        for k in keep:
            self.assertIn(k, out)
        self.assertEqual(n, removed)
        return out

    def test_left_edge(self):
        self.check("intro\n> [!personal] SECRET\n> more SECRET\n\nafter", ["intro", "after"])

    def test_indented_under_bullet(self):
        self.check("- item\n  > [!personal]\n  > SECRET\n\nafter", ["- item", "after"])

    def test_nested_in_other_callout(self):
        out = self.check(
            "> [!tier-3] Deal\n> keep this\n> > [!personal]\n> > SECRET\n>\n> tier text\n\nafter",
            ["[!tier-3]", "keep this", "tier text", "after"],
        )
        self.assertIn("> [!tier-3]", out)

    def test_opened_on_list_line(self):
        self.check("- > [!personal]\n  > SECRET\n- next item", ["- next item"])

    def test_lazy_line_after_box(self):
        self.check("> [!personal]\n> start of SECRET\ntail of SECRET\n\nafter", ["after"])

    def test_lazy_stops_at_heading(self):
        self.check("> [!personal]\n> SECRET\n# Heading\nbody", ["# Heading", "body"])

    def test_extra_names(self):
        out, n = strip("> [!family]\n> SECRET\n\nok", extra_names=["family"])
        self.assertNotIn(SECRET, out)
        self.assertEqual(n, 1)

    def test_other_callouts_untouched(self):
        text = "> [!note]\n> hello\n\n> > [!tip]\n> > there"
        out, n = strip(text)
        self.assertEqual(out, text)
        self.assertEqual(n, 0)

    def test_two_boxes(self):
        self.check("> [!personal]\n> SECRET\n\nmid\n\n> [!personal]\n> SECRET", ["mid"], removed=2)

    def test_nested_list_inside_callout_multiparagraph(self):
        self.check(
            "> [!tier-3] Outer\n> - > [!personal]\n>   > SECRET one\n>   >\n>   > SECRET two\n> - keep bullet",
            ["[!tier-3]", "- keep bullet"],
        )

    def test_trailing_blank_quote_line_does_not_eat_next_paragraph(self):
        self.check(
            "> [!personal]\n> SECRET\n>\nkeep business paragraph",
            ["keep business paragraph"],
        )

    def test_lazy_stops_at_thematic_break(self):
        self.check(
            "> [!personal]\n> SECRET\n---\nkeep after rule",
            ["---", "keep after rule"],
        )

    def test_foldable_callout(self):
        self.check("> [!personal]- Hidden\n> SECRET\n\nafter", ["after"])


if __name__ == "__main__":
    unittest.main()
