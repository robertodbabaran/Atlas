"""Append-only ledger helper for Atlas.

The ledger is a JSON Lines file: one entry per line. This module only ever adds
lines. It never rewrites, reorders or removes one. A correction is a new entry
whose "corrects" field names the entry it replaces; the old line stays.

Rules enforced here:
- status is one of the four confidence labels: label, weighed, estimate, unconfirmed
- an estimate carries a range [low, high] around its amount
- a missing amount is stored as null and stays null; it is never turned into 0
- ids are unique, and a correction must point at an entry that exists
- an entry can be corrected once. To change it again, correct the correction. Two corrections
  of the same entry would both count, so the second one is refused
- dates must exist on the calendar, and amounts must be finite numbers
- a line with a "meta" key and no "id" (for example a synthetic-data note) is not an entry

append() checks a new entry against the file. read() makes the same checks on every line, because
the ledger is a plain file and people edit plain files by hand.
"""
import json
import math
import re
from datetime import date
from pathlib import Path

LABELS = ("label", "weighed", "estimate", "unconfirmed")
UNITS = ("g", "ml", "item")
REQUIRED = ("id", "date", "slot", "food_id", "amount", "unit", "status")
DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


class LedgerError(ValueError):
    pass


def _is_number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _is_date(x):
    """True for a real calendar day written YYYY-MM-DD. 2099-02-30 has the shape but is not a day."""
    if not isinstance(x, str) or not DATE_RE.fullmatch(x):
        return False
    try:
        date.fromisoformat(x)
    except ValueError:
        return False
    return True


def validate(entry):
    """Raise LedgerError if the entry breaks a rule. Returns the entry unchanged."""
    if not isinstance(entry, dict):
        raise LedgerError("an entry must be an object")
    missing = [k for k in REQUIRED if k not in entry]
    if missing:
        raise LedgerError(f"missing fields: {', '.join(missing)}")
    if not isinstance(entry["id"], str) or not entry["id"]:
        raise LedgerError("id must be a non-empty string")
    if not _is_date(entry["date"]):
        raise LedgerError("date must be a real day written YYYY-MM-DD")
    if entry["status"] not in LABELS:
        raise LedgerError(f"status must be one of {', '.join(LABELS)}")
    if entry["unit"] not in UNITS:
        raise LedgerError(f"unit must be one of {', '.join(UNITS)}")
    amount = entry["amount"]
    if amount is not None and (not _is_number(amount) or amount < 0):
        raise LedgerError("amount must be a number of zero or more, or null when it is not known")
    if entry["status"] == "estimate" and amount is not None:
        rng = entry.get("range")
        if (not isinstance(rng, list) or len(rng) != 2 or not all(_is_number(x) for x in rng)
                or not rng[0] <= amount <= rng[1]):
            raise LedgerError("an estimate needs a range [low, high] that contains the amount")
    if "corrects" in entry and (not isinstance(entry["corrects"], str) or entry["corrects"] == entry["id"]):
        raise LedgerError("corrects must name another entry's id")
    return entry


def _check_links(entry, ids, corrected_by):
    """Rules that need the earlier entries: unique ids, and one correction per existing entry."""
    if entry["id"] in ids:
        raise LedgerError(f"id {entry['id']} is already in the ledger; ids are never reused")
    old = entry.get("corrects")
    if old is None:
        return
    if old not in ids:
        raise LedgerError(f"corrects points at {old}, which is not in the ledger")
    if old in corrected_by:
        raise LedgerError(f"{old} was already corrected by {corrected_by[old]}; correct {corrected_by[old]} instead")


def read(path):
    """Return the entries in file order. Meta lines are skipped. A bad line raises with its number."""
    entries, ids, corrected_by = [], set(), {}
    p = Path(path)
    if not p.exists():
        return entries
    with open(p, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as e:
                raise LedgerError(f"line {n}: not valid JSON ({e.msg})") from None
            if isinstance(obj, dict) and "meta" in obj and "id" not in obj:
                continue
            try:
                validate(obj)
                _check_links(obj, ids, corrected_by)
            except LedgerError as e:
                raise LedgerError(f"line {n}: {e}") from None
            entries.append(obj)
            ids.add(obj["id"])
            if "corrects" in obj:
                corrected_by[obj["corrects"]] = obj["id"]
    return entries


def append(path, entry):
    """Validate the entry against the rules and the existing file, then add it as one new line."""
    validate(entry)
    existing = read(path)
    _check_links(entry, {e["id"] for e in existing}, {e["corrects"]: e["id"] for e in existing if "corrects" in e})
    line = json.dumps(entry, ensure_ascii=False, sort_keys=True, allow_nan=False)
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(("" if _ends_with_newline(path) else "\n") + line + "\n")
    return entry


def _ends_with_newline(path):
    """True for an empty or missing file too. A file saved by hand may lack the last newline."""
    p = Path(path)
    if not p.exists() or p.stat().st_size == 0:
        return True
    with open(p, "rb") as f:
        f.seek(-1, 2)
        return f.read(1) == b"\n"


def current(entries):
    """Entries still in force: anything named by a later correction is left out.
    Corrections can chain (c corrects b corrects a); only the last one counts."""
    replaced = {e["corrects"] for e in entries if "corrects" in e}
    return [e for e in entries if e["id"] not in replaced]
