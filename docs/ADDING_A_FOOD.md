# Adding a food to the catalogue

The catalogue lists every food a ledger line can point to. A ledger line that names a food missing from the catalogue still counts as an entry, but its nutrient totals come out `null`. See `docs/MISSING_VALUES.md`.

## Fields

| Field | Meaning |
|---|---|
| `food_id` | Unique, lowercase, hyphenated. Never reused for a different food. |
| `name` | Plain-language name. |
| `per` | The basis the nutrient values refer to: a number and a unit, such as `100 g`, `100 ml` or `1 item`. |
| `nutrients` | Nutrient name to value, for that basis. Leave a nutrient out when it is not known; do not write `0`. |
| `source` | Where the values came from, in words a reader can follow up. See `docs/SOURCE_CITATION_RULES.md`. |
| `source_status` | One of `label`, `weighed`, `estimate`, `unconfirmed`. See `docs/CONFIDENCE_LABELS.md`. |

## Example (invented)

```
{"food_id": "sample-lentil-soup", "name": "Sample lentil soup", "per": "100 g",
 "nutrients": {"energy_kcal": 90, "protein_g": 6.0},
 "source": "invented for this page", "source_status": "estimate"}
```

## Rules

- The unit in `per` must match the unit on the ledger lines that use the food. A ledger line in `ml` against a catalogue basis in `g` cannot be converted, so its totals are `null` rather than guessed.
- A missing nutrient stays missing. A day total that depends on it is `null`, with the known part reported beside it.
- Change a food by adding a new `food_id` when its basis or source changes. Old ledger lines keep pointing at the old entry.
