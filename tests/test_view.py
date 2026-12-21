"""Tests for scripts/view.py: self-contained page, plain label, status words, deterministic."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import compare  # noqa: E402
import view  # noqa: E402


def doc():
    def c(v):
        return {"value": v, "low": v, "high": v, "missing_inputs": 0}
    targets = {"energy_kcal": {"kind": "range", "low": 100, "high": 200},
               "iron_mg": {"kind": "floor", "target": 5},
               "sodium_mg": {"kind": "ceiling", "target": 100}}
    days = [{"date": f"2099-01-0{i}", "label": "weighed", "entries": 2,
             "nutrients": {"energy_kcal": c(50 * i), "iron_mg": c(None) if i == 3 else c(6), "sodium_mg": c(150)}}
            for i in (1, 2, 3, 5)]
    return {"targets_order": list(targets), "days": compare.compare(days, targets)}


class ViewTests(unittest.TestCase):
    def test_page_is_marked_early_and_synthetic(self):
        self.assertIn("Early UI, incomplete. Synthetic data.", view.render(doc()))

    def test_page_is_self_contained(self):
        page = view.render(doc())
        self.assertNotRegex(page, r"https?://")
        self.assertNotIn("<script", page)
        self.assertNotIn("<link", page)

    def test_every_status_has_a_word(self):
        page = view.render(doc(), "2099-01-01")
        page += view.render(doc(), "2099-01-03")
        for word in ("under", "within", "over", "missing"):
            self.assertRegex(page, rf'class="chip {word}">[^<]*{word}')

    def test_defaults_to_the_latest_day_and_takes_a_date(self):
        self.assertIn("Day 2099-01-05", view.render(doc()))
        self.assertIn("Day 2099-01-02", view.render(doc(), "2099-01-02"))

    def test_week_table_shows_days_without_entries_as_such(self):
        page = view.render(doc())
        self.assertIn("no entries", page)
        self.assertEqual(len(re.findall(r'<th scope="col">\d\d-\d\d</th>', page)), 7)

    def test_deterministic(self):
        self.assertEqual(view.render(doc()), view.render(doc()))


if __name__ == "__main__":
    unittest.main()
