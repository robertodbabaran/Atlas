# Changelog

Notable changes to Atlas. The format follows Keep a Changelog. Nothing has been released yet, so everything is under Unreleased.

## Unreleased

### Added

Design documents
- Data model (`docs/DATA_MODEL.md`) and architecture overview (`docs/ARCHITECTURE.md`).
- Device-neutral biometrics schema proposal (`docs/SOURCE_SCHEMA.md`).
- Confidence labels, with the rule that a total inherits its weakest label (`docs/CONFIDENCE_LABELS.md`), and a practical guide to choosing one (`docs/SOURCES_AND_LABELS.md`).
- File format examples (`docs/FILE_FORMATS.md`).
- Corrections as new lines that supersede old ones (`docs/CORRECTIONS.md`).
- Freshness banner design (`docs/FRESHNESS_BANNER.md`).
- Day-quality rule for the 30-day matrix (`docs/DAY_QUALITY_RULE.md`).
- Sample data policy (`docs/SAMPLE_DATA.md`), privacy boundary (`docs/PRIVACY_BOUNDARY.md`), glossary (`docs/GLOSSARY.md`), knowledge entry template (`docs/KNOWLEDGE_ENTRY_TEMPLATE.md`), roadmap (`docs/ROADMAP.md`) and how to run the tests (`docs/TESTING.md`).

Configuration
- Meal slots (`config/meal_slots.json`).
- Targets example with placeholders only; Atlas ships no default targets (`config/targets.example.json`).

Code
- Append-only ledger helper (`scripts/ledger.py`).
- Sample data generator (`scripts/make_sample.py`) and its synthetic output (`data/sample/`).
- Export of daily totals and a freshness file (`scripts/export.py`).
- Comparison of daily totals with a targets file (`scripts/compare.py`) and a static page of targets versus actual (`scripts/view.py`), with an invented targets file and a wider sample catalogue.
- Tests for every script (`tests/`), run by a CI workflow on every push (`.github/workflows/ci.yml`).

### Fixed
- Two corrections of the same entry both counted, so a meal could be totalled twice. The second is now refused.
- Appending to a file with no final newline joined two entries on one line and made the ledger unreadable.
- Dates that do not exist, `NaN` amounts, and duplicate ids or dangling corrections in a hand-edited file were accepted.
- Totals were rounded to one decimal before being compared with targets, so 6.48 passed a floor of 6.5, and small values became 0.

Repository
- Bug report and feature request issue templates.

### Not built yet
The 30-day view and the 30-day matrix. No licence has been chosen, and no version has been tagged.
