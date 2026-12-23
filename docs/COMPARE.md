# compare.py: targets versus actual

`scripts/compare.py` reads the daily totals that `scripts/export.py` writes and a targets file, and writes `compare.json`: for every day and every nutrient that has a target, the actual, the target, the percent of target and a status.
Every claim below was run on the synthetic sample (invented foods, 2099 dates). The commands are exact.

## Run it

```
python scripts/make_sample.py --out data/sample --check
python scripts/export.py --ledger data/sample/ledger.synthetic.jsonl --catalogue data/sample/catalogue.extended.synthetic.json --out out --as-of 2099-01-31
python scripts/compare.py --totals out/daily_totals.json --targets config/targets.synthetic.json --out out
python scripts/view.py --compare out/compare.json --out out/view.html
```

Printed, in order:

```
sample data matches a fresh run
25 days exported; latest entry 2099-01-30; fresh
25 days x 11 targets compared; missing 71, over 13, under 110, within 81
wrote out\view.html (10297 bytes)
```

The sample ledger and its catalogue come from `make_sample.py`. `data/sample/catalogue.extended.synthetic.json` is a second catalogue with the same food ids and more invented nutrients (carbohydrate, fat and six micronutrients), so there is something to compare. A test checks that its energy, protein, fibre and sodium values equal the published catalogue.

## Targets file

`config/targets.synthetic.json` uses the schema of `config/targets.example.json`. Each nutrient is an object with a `kind`:

| kind | fields | under | within | over |
|---|---|---|---|---|
| range | `low`, `high` | below low | low to high, edges included | above high |
| floor | `target` | below target | at or above target | never |
| ceiling | `target` | never | at or below target | above target |

Entries with another kind (the example file's `completeness_min`) are not compared. They are listed under `skipped_targets` in the output. `python scripts/compare.py` on the synthetic file skips nothing (`skipped_targets` is `[]`).

Every number in the synthetic file is invented and says so in its `source` field.

## What each row holds

`pct_of_target` is actual divided by target times 100, to one decimal. For a range the divisor is the midpoint of low and high.

A row from the run, 2099-01-28 (label `weighed`):

```
{'actual': 29.0, 'kind': 'ceiling', 'nutrient': 'fat_g', 'pct_of_target': 107.4, 'status': 'over', 'target': 27}
{'actual': 843.0, 'kind': 'ceiling', 'nutrient': 'sodium_mg', 'pct_of_target': 95.8, 'status': 'within', 'target': 880}
```

## Rules, and the run or test that shows each

| Rule | Shown by |
|---|---|
| Missing stays missing. `actual` is null, `pct_of_target` is null, status is `missing`. It is never 0. | 2099-01-27 (label `unconfirmed`): the energy row is `{'actual': None, 'pct_of_target': None, 'status': 'missing', 'known_sum': 480.0, ...}`. Tests `MissingTests`. |
| `known_sum` rides along on a missing row. It is what the known inputs add up to, never the total. | Same row. |
| A nutrient the totals file does not list is missing. | `test_nutrient_absent_from_the_totals_is_missing` |
| A null target gives status `no_target` and no percent. The actual still shows. | `test_null_target_gives_no_target_not_a_status` |
| A real zero is not missing. | `test_zero_actual_is_a_real_zero_not_missing` |
| The day's label is copied from export and never changed. The weakest label among the day's entries wins in `export.py`; compare.py adds nothing. | `test_the_days_label_is_carried_through_unchanged`, `test_a_weak_label_stays_weak_even_when_the_figure_looks_fine` |
| When export gave an estimate range, the row carries `actual_low`, `actual_high` and `status_certain`. `false` means the status changes somewhere inside the range. | `EstimateTests`. On the sample, 14 rows are `status_certain: false`. |
| Same inputs give the same bytes. No timestamp is written. The output holds sha-256 hashes of both inputs. | `python scripts/compare.py ... --out /tmp/c2` then `cmp out/compare.json /tmp/c2/compare.json` printed no difference. `test_output_is_deterministic` |
| The run prints one summary line. | `test_summary_is_one_line` |

## The view

`python scripts/view.py --compare out/compare.json --out out/view.html [--date YYYY-MM-DD]` writes one HTML page with inline CSS, no script, no font and no network request (`grep -c "http" out/view.html` printed `0`). It is marked "Early UI, incomplete. Synthetic data."

- The latest day in `compare.json` is shown unless `--date` is given. On the sample the latest day, 2099-01-30, is `unconfirmed` and every figure on it is missing, so the page shows grey "missing" bars. `--date 2099-01-28` shows a day with figures.
- Bars cover 0 to 150 percent of target. A dark tick marks 100 percent.
- Colour: red under target, green within, amber over, grey missing. Each status is also a word and a symbol (under, within, over, missing), so colour is not the only signal.
- The 7-day table ends on the shown day. A day with no entries reads "no entries", not zero.
- Screenshots at 1400 and 390 px were taken with Playwright. Neither width scrolls sideways (document scroll width equalled the viewport width). The 7-day table scrolls inside its own box at 390 px.

## Tests

`tests/test_compare.py` (23 tests) and `tests/test_view.py` (6 tests), run together with the earlier ledger, sample and export tests (28): 57 tests, all passing.

## Limits

- A target is compared as given. Nothing here says what a target should be.
- Units are not converted. A target and its totals must use the same unit, as the nutrient key says (`_mg`, `_g`, `_kcal`).
- Fibre is spelled `fibre_g`, matching the published sample catalogue.
