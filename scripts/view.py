"""Write one static HTML page from compare.json: targets versus actual.

    python scripts/view.py --compare out/compare.json --out out/view.html
    python scripts/view.py --compare out/compare.json --out out/view.html --date 2099-01-28

Shows macros and micronutrients against their targets for one day (the latest day in
compare.json unless --date is given), with a bar and a status word on every figure,
then a 7-day table ending on that day. The page is self-contained: inline CSS, no
scripts, no fonts, no network requests. Early UI, incomplete.

Colours: red under target, green within, amber over. Status is also written as a word
and a symbol, so colour is never the only signal. A missing figure is grey and says "missing".
"""
import argparse
import html
import json
import sys
from datetime import date, timedelta
from pathlib import Path

MACROS = ("energy_kcal", "protein_g", "carbs_g", "fat_g", "fibre_g")
NAMES = {"energy_kcal": "Energy", "protein_g": "Protein", "carbs_g": "Carbohydrate", "fat_g": "Fat",
         "fibre_g": "Fibre", "iron_mg": "Iron", "magnesium_mg": "Magnesium", "potassium_mg": "Potassium",
         "sodium_mg": "Sodium", "zinc_mg": "Zinc", "vitamin_c_mg": "Vitamin C"}
SYMBOL = {"under": "▼", "within": "●", "over": "▲", "missing": "–", "no_target": "?"}
WORD = {"under": "under", "within": "within", "over": "over", "missing": "missing", "no_target": "no target"}
BAR_MAX = 150.0  # the bar track covers 0 to 150 percent of target; the tick marks 100


def esc(x):
    return html.escape(str(x), quote=True)


def unit_of(key):
    for suffix, unit in (("_kcal", "kcal"), ("_mg", "mg"), ("_g", "g")):
        if key.endswith(suffix):
            return unit
    return ""


def label_of(key):
    return NAMES.get(key) or key.rsplit("_", 1)[0].replace("_", " ").capitalize()


def fmt(x):
    if x is None:
        return "–"
    return f"{x:g}"


def target_text(row):
    u = unit_of(row["nutrient"])
    if row["kind"] == "range":
        lo, hi = row.get("target_low"), row.get("target_high")
        if lo is None or hi is None:
            return "target not set"
        return f"{fmt(lo)} to {fmt(hi)} {u}"
    t = row.get("target")
    if t is None:
        return "target not set"
    return f"{'at least' if row['kind'] == 'floor' else 'at most'} {fmt(t)} {u}"


def bar(row):
    pct = row.get("pct_of_target")
    width = 0 if pct is None else max(0.0, min(pct, BAR_MAX)) / BAR_MAX * 100.0
    title = "no figure for this day" if pct is None else f"{pct:g}% of target"
    return (f'<div class="track" role="img" aria-label="{esc(title)}"><div class="fill {row["status"]}" '
            f'style="width:{width:.1f}%"></div><div class="tick"></div></div>')


def figure(row):
    s = row["status"]
    actual = "missing" if row["actual"] is None else f'{fmt(row["actual"])} {unit_of(row["nutrient"])}'
    pct = "" if row.get("pct_of_target") is None else f' &middot; {row["pct_of_target"]:g}%'
    note = ""
    if row.get("status_certain") is False:
        note = ' <span class="note">estimate range crosses a limit</span>'
    elif row["actual"] is None and row.get("known_sum") is not None:
        note = f' <span class="note">known part only: {fmt(row["known_sum"])}</span>'
    return (f'<div class="fig"><div class="head"><span class="name">{esc(label_of(row["nutrient"]))}</span>'
            f'<span class="chip {s}">{SYMBOL[s]} {WORD[s]}</span></div>'
            f'{bar(row)}<div class="meta">{esc(actual)}{pct} &middot; target {esc(target_text(row))}{note}</div></div>')


def section(title, rows):
    if not rows:
        return ""
    return f'<h2>{esc(title)}</h2><div class="grid">' + "".join(figure(r) for r in rows) + "</div>"


def week_table(days, end, order):
    by_date = {d["date"]: d for d in days}
    window = [(date.fromisoformat(end) - timedelta(days=i)).isoformat() for i in range(6, -1, -1)]
    head = "".join(f'<th scope="col">{esc(d[5:])}</th>' for d in window)
    lab = "".join(f'<td class="lab">{esc(by_date[d]["label"]) if d in by_date else "no entries"}</td>' for d in window)
    body = [f'<tr><th scope="row">Confidence label</th>{lab}</tr>']
    for key in order:
        cells = []
        for d in window:
            row = next((r for r in by_date[d]["rows"] if r["nutrient"] == key), None) if d in by_date else None
            if row is None:
                cells.append('<td class="none">–</td>')
                continue
            pct = "" if row.get("pct_of_target") is None else f' {row["pct_of_target"]:g}'
            cells.append(f'<td class="{row["status"]}">{SYMBOL[row["status"]]}{pct}</td>')
        body.append(f'<tr><th scope="row">{esc(label_of(key))}</th>{"".join(cells)}</tr>')
    return (f'<h2>Last 7 days, % of target</h2><div class="scroll"><table><thead><tr><th scope="col">Nutrient</th>{head}'
            f'</tr></thead><tbody>{"".join(body)}</tbody></table></div>'
            '<p class="legend">▼ under &nbsp; ● within &nbsp; ▲ over &nbsp; – missing or no entries. '
            'Days with no entries are shown as "no entries", not as zero.</p>')


CSS = """
*{box-sizing:border-box}body{margin:0;font:16px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:#1c2024;background:#f6f7f8}
main{max-width:980px;margin:0 auto;padding:16px}
.banner{background:#fff4d6;border:1px solid #e0b84a;border-radius:6px;padding:10px 12px;font-weight:600}
h1{font-size:1.4rem;margin:16px 0 4px}h2{font-size:1.1rem;margin:24px 0 8px}
.sub{color:#4a5560;margin:0 0 8px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:10px}
.fig{background:#fff;border:1px solid #d9dde1;border-radius:6px;padding:10px 12px}
.head{display:flex;justify-content:space-between;align-items:baseline;gap:8px}.name{font-weight:600}
.chip{font-size:.85rem;font-weight:700;padding:1px 8px;border-radius:10px;color:#fff;white-space:nowrap}
.chip.under{background:#b3261e}.chip.within{background:#1e7a3c}.chip.over{background:#9a6200}
.chip.missing,.chip.no_target{background:#5f6b76}
.track{position:relative;height:12px;background:#e6e9ec;border-radius:6px;margin:8px 0 6px;overflow:hidden}
.fill{height:100%}.fill.under{background:#d33b30}.fill.within{background:#2e9e55}.fill.over{background:#e0980a}
.fill.missing,.fill.no_target{background:#9aa5af}
.tick{position:absolute;left:66.67%;top:0;bottom:0;width:2px;background:#1c2024}
.meta{font-size:.9rem;color:#33404b}.note{color:#7a4b00;font-weight:600}
.scroll{overflow-x:auto;background:#fff;border:1px solid #d9dde1;border-radius:6px}
table{border-collapse:collapse;width:100%;min-width:580px;font-size:.9rem}
th,td{padding:6px 8px;border-bottom:1px solid #e6e9ec;text-align:right;white-space:nowrap}
th[scope=row],thead th:first-child{text-align:left;position:sticky;left:0;background:#fff}
thead th{background:#eef0f2;font-weight:600}
td.under{background:#fbe3e1;color:#8c1c15}td.within{background:#dff1e5;color:#14582a}td.over{background:#fdecc8;color:#6e4500}
td.missing,td.none,td.lab{color:#5f6b76}td.lab{font-size:.8rem}
.legend,.foot{font-size:.85rem;color:#4a5560}
@media (max-width:480px){main{padding:10px}h1{font-size:1.25rem}.grid{grid-template-columns:1fr}}
"""


def render(doc, day=None):
    days = doc["days"]
    if not days:
        raise SystemExit("compare.json has no days")
    chosen = next((d for d in days if d["date"] == day), None) if day else days[-1]
    if chosen is None:
        raise SystemExit(f"no day {day} in compare.json")
    order = doc.get("targets_order") or [r["nutrient"] for r in chosen["rows"]]
    macros = [r for r in chosen["rows"] if r["nutrient"] in MACROS]
    micros = [r for r in chosen["rows"] if r["nutrient"] not in MACROS]
    label = chosen.get("label") or "none"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Atlas: targets versus actual (early UI, synthetic data)</title><style>{CSS}</style></head>
<body><main>
<p class="banner">Early UI, incomplete. Synthetic data.</p>
<h1>Targets versus actual</h1>
<p class="sub">Day {esc(chosen["date"])} &middot; {esc(chosen.get("entries"))} entries &middot; weakest confidence label that day: <strong>{esc(label)}</strong></p>
{section("Macros", macros)}
{section("Micronutrients", micros)}
{week_table(days, chosen["date"], order)}
<p class="foot">The bar covers 0 to 150% of target; the dark tick marks 100%. Invented targets and invented foods, not advice.
A missing figure means an input was not recorded; it is never counted as zero.</p>
</main></body></html>
"""


def main(argv=None):
    ap = argparse.ArgumentParser(description="Write a static HTML page from compare.json.")
    ap.add_argument("--compare", required=True, help="compare.json from compare.py")
    ap.add_argument("--out", required=True, help="the HTML file to write")
    ap.add_argument("--date", help="day to show, YYYY-MM-DD (default: the latest day in compare.json)")
    a = ap.parse_args(argv)
    doc = json.loads(Path(a.compare).read_text(encoding="utf-8"))
    text = render(doc, a.date)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"wrote {out} ({len(text)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
