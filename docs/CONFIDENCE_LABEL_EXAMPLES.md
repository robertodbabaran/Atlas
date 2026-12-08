# Choosing a label: examples

Every ledger entry carries one of four labels: `label`, `weighed`, `estimate` or `unconfirmed`. `docs/CONFIDENCE_LABELS.md` defines them and `docs/SOURCES_AND_LABELS.md` explains how a source maps to a label. This page shows the choice on invented cases.

| What happened | Label | Why |
|---|---|---|
| Portion read off the package, per-serving figures printed on the package | `label` | The figure comes from the package, not from a guess. |
| Portion put on a scale, nutrient values taken from the catalogue | `weighed` | The amount is measured. The catalogue figure still has its own source. |
| Portion judged by eye, "about a cup" | `estimate` | Needs a `range`, for example `[200, 300]`. |
| Ate it, cannot say how much | `unconfirmed` | The amount is `null`. It is not 0 and not a guess. |

## Two cases that look alike

**A restaurant meal with a posted menu figure.** The figure is a published number for a standard portion, not a measure of what was served. Log the amount as `estimate` and cite the menu in the catalogue entry's `source`.

**A homemade dish weighed after cooking, catalogue entry per raw weight.** The amount is weighed, but the catalogue basis does not match it. Either add a catalogue entry for the cooked food or log the raw weight. If neither is possible, log `estimate` with a range, because the conversion is a guess.

## Upgrading later

A label can only get stronger by adding a correction line that points at the old one. See `docs/CORRECTIONS.md`. Nothing is relabelled in place.

## When in doubt

Pick the weaker label. A day carries the weakest label among its entries (`docs/WEAKEST_LABEL_RULE.md`), so an honest weak label costs one day's confidence. A strong label that was not earned costs the whole record its meaning.
