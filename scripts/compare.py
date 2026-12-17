"""Compare daily totals with a targets file: targets versus actual.

    python scripts/compare.py --totals out/daily_totals.json \
        --targets config/targets.synthetic.json --out out/

Reads daily_totals.json (written by export.py) and a targets file shaped like
config/targets.example.json. Writes compare.json into --out: for each day and each
nutrient that has a target entry, the actual, the target, pct_of_target and a status.

Target kinds:
  range    {"low": n, "high": n}   under below low, within from low to high, over above high
  floor    {"target": n}           under below the target, otherwise within (never over)
  ceiling  {"target": n}           over above the target, otherwise within (never under)
Entries with any other kind (for example completeness_min) are listed under "skipped".

pct_of_target is actual / target * 100, rounded to 1 decimal. For a range the
denominator is the midpoint of low and high.

Rules:
- A missing actual stays missing: actual is null, pct_of_target is null, status is "missing".
  It is never turned into 0. A nutrient that the totals file does not list is missing too.
- A target whose number is null gives status "no_target" and pct_of_target null.
- Each day carries the label export.py gave it, which is the weakest confidence label among
  that day's entries. compare.py copies it and never upgrades it.
- When export gave a low and high estimate range, the row carries actual_low and actual_high
  and status_certain says whether under/within/over holds across the whole range.
- No timestamps are written: the same inputs give the same bytes.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

KINDS = ("range", "floor", "ceiling")


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def load_targets(path):
    """Return (targets, skipped). targets maps nutrient -> entry for supported kinds, in file order."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    targets, skipped = {}, []
    for key, entry in data.items():
        if not isinstance(entry, dict):
            continue  # note, version and similar
        if entry.get("kind") in KINDS:
            targets[key] = entry
        else:
            skipped.append(key)
    return targets, skipped


def target_value(entry):
    """The number pct_of_target divides by, or None if the target is not set."""
    if entry["kind"] == "range":
        lo, hi = entry.get("low"), entry.get("high")
        if not (_num(lo) and _num(hi)):
            return None
        return (lo + hi) / 2.0
    t = entry.get("target")
    return t if _num(t) else None


def status_of(entry, actual):
    """under / within / over for a known actual and a set target; None if the target is not set."""
    kind = entry["kind"]
    if kind == "range":
        lo, hi = entry.get("low"), entry.get("high")
        if not (_num(lo) and _num(hi)):
            return None
        return "under" if actual < lo else "over" if actual > hi else "within"
    t = entry.get("target")
    if not _num(t):
        return None
    if kind == "floor":
        return "under" if actual < t else "within"
    return "over" if actual > t else "within"


def compare_row(nutrient, entry, cell):
    cell = cell or {}
    actual = cell.get("value")
    row = {"nutrient": nutrient, "kind": entry["kind"], "actual": actual}
    if entry["kind"] == "range":
        row["target_low"], row["target_high"] = entry.get("low"), entry.get("high")
    else:
        row["target"] = entry.get("target")
    tv = target_value(entry)
    if actual is None:
        row["pct_of_target"], row["status"] = None, "missing"
        if cell.get("known_sum") is not None:
            row["known_sum"] = cell["known_sum"]  # what the known inputs add up to; never the total
        return row
    if tv is None:
        row["pct_of_target"], row["status"] = None, "no_target"
        return row
    row["pct_of_target"] = round(actual / tv * 100.0, 1) if tv else None
    row["status"] = status_of(entry, actual)
    lo, hi = cell.get("low"), cell.get("high")
    if _num(lo) and _num(hi) and (lo, hi) != (actual, actual):
        row["actual_low"], row["actual_high"] = lo, hi
        row["status_certain"] = status_of(entry, lo) == status_of(entry, hi) == row["status"]
    return row


def compare(days, targets):
    out = []
    for day in days:
        nutrients = day.get("nutrients", {})
        out.append({"date": day["date"], "label": day.get("label"), "entries": day.get("entries"),
                    "rows": [compare_row(k, e, nutrients.get(k)) for k, e in targets.items()]})
    return out


def _write(path, obj):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Compare daily totals with targets.")
    ap.add_argument("--totals", required=True, help="daily_totals.json from export.py")
    ap.add_argument("--targets", required=True, help="a targets file shaped like targets.example.json")
    ap.add_argument("--out", required=True, help="folder to write compare.json into")
    a = ap.parse_args(argv)
    days = json.loads(Path(a.totals).read_text(encoding="utf-8"))
    targets, skipped = load_targets(a.targets)
    result = compare(days, targets)
    doc = {
        "targets_order": list(targets),
        "skipped_targets": skipped,
        "inputs": {name: hashlib.sha256(Path(p).read_bytes()).hexdigest()
                   for name, p in (("daily_totals", a.totals), ("targets", a.targets))},
        "days": result,
    }
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    _write(out / "compare.json", doc)
    counts = {}
    for d in result:
        for r in d["rows"]:
            counts[r["status"]] = counts.get(r["status"], 0) + 1
    tally = ", ".join(f"{k} {counts[k]}" for k in sorted(counts))
    print(f"{len(result)} days x {len(targets)} targets compared; {tally or 'nothing to compare'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
