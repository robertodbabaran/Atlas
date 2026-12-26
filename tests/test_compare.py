"""Tests for scripts/compare.py. Small invented inputs, plus one run on the synthetic sample."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import compare  # noqa: E402


def cell(v, lo=None, hi=None, **kw):
    d = {"value": v, "low": v if lo is None else lo, "high": v if hi is None else hi, "missing_inputs": 0}
    d.update(kw)
    return d


def day(date, label="weighed", **nutrients):
    return {"date": date, "label": label, "entries": 3, "nutrients": nutrients}


RANGE = {"kind": "range", "low": 100, "high": 200}
FLOOR = {"kind": "floor", "target": 50}
CEILING = {"kind": "ceiling", "target": 30}


def one(entry, actual, **kw):
    c = cell(actual, **kw) if actual is not None else {"value": None}
    return compare.compare_row("x_g", entry, c)


class StatusTests(unittest.TestCase):
    def test_range_under_within_over_and_edges(self):
        self.assertEqual(one(RANGE, 99.9)["status"], "under")
        self.assertEqual(one(RANGE, 100)["status"], "within")
        self.assertEqual(one(RANGE, 200)["status"], "within")
        self.assertEqual(one(RANGE, 200.1)["status"], "over")

    def test_range_pct_uses_the_midpoint(self):
        self.assertEqual(one(RANGE, 150)["pct_of_target"], 100.0)
        self.assertEqual(one(RANGE, 75)["pct_of_target"], 50.0)

    def test_floor_is_under_or_within_never_over(self):
        self.assertEqual(one(FLOOR, 49)["status"], "under")
        self.assertEqual(one(FLOOR, 50)["status"], "within")
        self.assertEqual(one(FLOOR, 500)["status"], "within")
        self.assertEqual(one(FLOOR, 25)["pct_of_target"], 50.0)

    def test_ceiling_is_within_or_over_never_under(self):
        self.assertEqual(one(CEILING, 0)["status"], "within")
        self.assertEqual(one(CEILING, 30)["status"], "within")
        self.assertEqual(one(CEILING, 30.1)["status"], "over")
        self.assertEqual(one(CEILING, 45)["pct_of_target"], 150.0)

    def test_zero_actual_is_a_real_zero_not_missing(self):
        r = one(FLOOR, 0)
        self.assertEqual((r["actual"], r["status"], r["pct_of_target"]), (0, "under", 0.0))


class MissingTests(unittest.TestCase):
    def test_missing_actual_stays_null_and_is_not_zero(self):
        r = compare.compare_row("x_g", FLOOR, {"value": None, "low": None, "high": None,
                                                "known_sum": 12.5, "missing_inputs": 1})
        self.assertIsNone(r["actual"])
        self.assertIsNone(r["pct_of_target"])
        self.assertEqual(r["status"], "missing")
        self.assertEqual(r["known_sum"], 12.5)  # reported beside it, never as the actual

    def test_nutrient_absent_from_the_totals_is_missing(self):
        out = compare.compare([day("2099-01-01", other=cell(1))], {"x_g": FLOOR})
        row = out[0]["rows"][0]
        self.assertEqual((row["actual"], row["status"]), (None, "missing"))

    def test_null_target_gives_no_target_not_a_status(self):
        for entry in ({"kind": "floor", "target": None}, {"kind": "range", "low": None, "high": 5},
                      {"kind": "ceiling"}):
            r = one(entry, 10)
            self.assertEqual((r["status"], r["pct_of_target"]), ("no_target", None))
            self.assertEqual(r["actual"], 10)

    def test_missing_wins_over_no_target(self):
        r = compare.compare_row("x_g", {"kind": "floor", "target": None}, {"value": None})
        self.assertEqual(r["status"], "missing")


class EstimateTests(unittest.TestCase):
    def test_range_inside_one_status_is_certain(self):
        r = one(RANGE, 150, lo=127, hi=187)
        self.assertEqual((r["status"], r["status_certain"]), ("within", True))

    def test_range_crossing_a_limit_is_flagged(self):
        r = one(RANGE, 190, lo=165, hi=230)
        self.assertEqual((r["status"], r["status_certain"]), ("within", False))

    def test_exact_values_carry_no_range_fields(self):
        self.assertNotIn("status_certain", one(RANGE, 150))


class LoadTests(unittest.TestCase):
    def test_load_targets_keeps_supported_kinds_in_file_order_and_skips_others(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "t.json"
            p.write_text(json.dumps({"note": "n", "version": 1, "b_g": FLOOR, "a_g": CEILING,
                                     "completeness_min": {"kind": "share of expected entries logged",
                                                          "value": None}}), encoding="utf-8")
            targets, skipped = compare.load_targets(p)
        self.assertEqual(list(targets), ["b_g", "a_g"])
        self.assertEqual(skipped, ["completeness_min"])


class LabelAndOutputTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.totals = self.dir / "daily_totals.json"
        self.targets = self.dir / "targets.json"
        self.totals.write_text(json.dumps([
            day("2099-01-01", "label", x_g=cell(60)),
            day("2099-01-02", "weighed", x_g=cell(10)),
            day("2099-01-03", "estimate", x_g=cell(None)),
            day("2099-01-04", "unconfirmed", x_g=cell(60)),
        ]), encoding="utf-8")
        self.targets.write_text(json.dumps({"x_g": FLOOR}), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_main(self, name):
        out = self.dir / name
        args = ["--totals", str(self.totals), "--targets", str(self.targets), "--out", str(out)]
        self.assertEqual(compare.main(args), 0)
        return (out / "compare.json").read_bytes()

    def test_the_days_label_is_carried_through_unchanged(self):
        doc = json.loads(self.run_main("a"))
        self.assertEqual([d["label"] for d in doc["days"]], ["label", "weighed", "estimate", "unconfirmed"])

    def test_a_weak_label_stays_weak_even_when_the_figure_looks_fine(self):
        last = json.loads(self.run_main("a"))["days"][-1]
        self.assertEqual((last["label"], last["rows"][0]["status"]), ("unconfirmed", "within"))

    def test_statuses_per_day(self):
        doc = json.loads(self.run_main("a"))
        self.assertEqual([d["rows"][0]["status"] for d in doc["days"]], ["within", "under", "missing", "within"])

    def test_output_is_deterministic(self):
        self.assertEqual(self.run_main("a"), self.run_main("b"))

    def test_output_has_no_timestamp_and_hashes_its_inputs(self):
        doc = json.loads(self.run_main("a"))
        self.assertEqual(set(doc), {"days", "inputs", "skipped_targets", "targets_order"})
        self.assertEqual(set(doc["inputs"]), {"daily_totals", "targets"})

    def test_summary_is_one_line(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.run_main("a")
        lines = buf.getvalue().strip().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertIn("4 days x 1 targets compared", lines[0])
        self.assertIn("missing 1", lines[0])


class SampleTests(unittest.TestCase):
    """One run on the synthetic sample, with the checked-in invented targets."""

    def test_sample_run(self):
        sample = ROOT / "data" / "sample"
        if not (sample / "ledger.synthetic.jsonl").exists():
            self.skipTest("run make_sample.py first")
        import export  # noqa: E402
        days, _ = export.export(sample / "ledger.synthetic.jsonl",
                                sample / "catalogue.extended.synthetic.json", "2099-01-31")
        targets, skipped = compare.load_targets(ROOT / "config" / "targets.synthetic.json")
        self.assertEqual(skipped, [])
        self.assertEqual(len(targets), 11)
        result = compare.compare(days, targets)
        self.assertEqual(len(result), len(days))
        statuses = {r["status"] for d in result for r in d["rows"]}
        self.assertTrue({"under", "within", "over", "missing"} <= statuses)
        for d, src in zip(result, days):
            self.assertEqual(d["label"], src["label"])
            for r in d["rows"]:
                if r["status"] == "missing":
                    self.assertIsNone(r["actual"])

    def test_a_total_just_under_a_floor_is_under(self):
        # 6 January in the sample has 6.48 mg of iron against a floor of 6.5. Rounded to 6.5 it would pass.
        import export  # noqa: E402
        sample = ROOT / "data" / "sample"
        days, _ = export.export(sample / "ledger.synthetic.jsonl",
                                sample / "catalogue.extended.synthetic.json", "2099-01-31")
        targets, _ = compare.load_targets(ROOT / "config" / "targets.synthetic.json")
        day6 = next(d for d in compare.compare(days, targets) if d["date"] == "2099-01-06")
        iron = next(r for r in day6["rows"] if r["nutrient"] == "iron_mg")
        self.assertEqual((iron["actual"], iron["status"]), (6.48, "under"))

    def test_extended_catalogue_matches_the_published_sample_foods(self):
        import make_sample  # noqa: E402
        ext = json.loads((ROOT / "data" / "sample" / "catalogue.extended.synthetic.json").read_text(encoding="utf-8"))
        ours = {f["food_id"]: f for f in ext["foods"]}
        theirs = {f["food_id"]: f for f in make_sample.FOODS}
        self.assertEqual(set(ours), set(theirs))
        for fid, f in theirs.items():
            self.assertEqual(ours[fid]["per"], f["per"])
            for k, v in f["nutrients"].items():
                self.assertEqual(ours[fid]["nutrients"][k], v, (fid, k))


class ConfigTests(unittest.TestCase):
    def test_every_invented_target_says_so(self):
        data = json.loads((ROOT / "config" / "targets.synthetic.json").read_text(encoding="utf-8"))
        for k, v in data.items():
            if isinstance(v, dict):
                self.assertEqual(v["source"], "invented for the synthetic sample, not advice", k)
                self.assertIn(v["kind"], compare.KINDS)


if __name__ == "__main__":
    unittest.main()
