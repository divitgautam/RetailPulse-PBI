# Scorecard: RetailPulse-PBI

Reviewer: Claude (scorer subagent), rubric `D:\Wolf\PBI\_knowledge\dashboard_scorecard.md` (v1). Date: 29 Nov 2026. Round 6 (previous: 9.75).

**Evidence reviewed this round**
- PDF export `docs/dashboard/RetailPulse-PBI.pdf`, all five pages viewed at 1600 px.
- `docs/reconciliation.md`: 31 of 31 headline numbers match an independent recomputation from the source workbook.
- Preflight re-run tonight: model lint, BPA (27 rules), Tabular Editor BPA (71 rules, 0 failing), report layout check (no overlaps, titles and subtitles fit, alt text everywhere) and cache check all PASSED.
- Dynamic-text check (`_build/check_text_lengths.py`): 30 title and change-line combinations over every slicer combination, all within the length that fits.
- Forecast band colour `#9A86E8` is documented at 3.0:1 on white (graphics threshold); muted caption `#5B6C86` is 4.87:1 on `#F1F5F9`.

| # | Criterion | Score | Evidence | Remaining gap and fix |
|---|---|---|---|---|
| 1 | Purpose and message | 1.0 | Every page title states a finding with a number (53% of buyers / 76% of profit; Beauty leads with 27% of profit; PPAC 1.3% below last year, 6.0% below target; 2026 profit about 96.9 L). Titles follow slicers; static narrative is labelled "(all customers)". | none |
| 2 | Data trust and accuracy | 1.0 | 31 of 31 reconcile; footer on every page gives source, period, refresh date and caveats; definitions in the header subtitles; data audit notes on page 4. | none |
| 3 | KPI design | 1.0 | Each card has a change line (vs last year, vs target, or context); PPAC decomposes into orders per customer, order value and margin with owners; status colours plus arrows. | none |
| 4 | Chart choice and honesty | 1.0 | Bars from zero and sorted; no dual axes; PPAC vs target is a single-axis line; forecast shows P10 to P90 and a backtest; 100% stacked bar uses the right denominator. | none |
| 5 | Layout and hierarchy | 1.0 | Same template on all five pages; cards, two rows, footer, navigator; nothing clipped or overlapping in the export; at most 6 visuals per page; card values no longer touch change lines. Nit, not scored: the text panels on pages 3 to 5 and the PPAC table panel leave 20 to 25% empty white space at the bottom. | optional: shorten those panels or enlarge text |
| 6 | Colour and accessibility | 1.0 | Colour encodes meaning (slate one-time, violet recurring, orange target/discount); change lines use AA colour plus arrows; caption 4.87:1; band lines 3.0:1; alt text on all visuals (layout check). Colour-blind simulation from the earlier round still applies, as the palette is unchanged. | none |
| 7 | Declutter, text, formatting | 1.0 | Indian units throughout, direct labels, units in subtitles, one font family, no clipped text anywhere in the export. Nit: the forecast y-axis has no unit on the axis (the unit is in the subtitle) and the page 1 quarter labels are rotated. | optional |
| 8 | Interaction, navigation, devices | 0.75 | See the note below. Visible in the PDF: synced Segment slicer, defaults, single-select scenario slicers, navigator on every page, "right-click for detail" hints. | add a visible Clear filters (bookmark) button on pages 1 to 3; save a screenshot of the drill-through, tooltip and mobile layout into `docs/review/` as first-hand evidence |
| 9 | Insight and action | 1.0 | Eight ranked, quantified findings; sized plan (levers 8.8 to 16 L, plan 20 to 28 L, 20 to 29% of baseline), overlap stated; forecast with 80% range and backtest. | none |
| 10 | Model and engineering | 1.0 | BPA 27/27 and Tabular Editor 71 rules with 0 failing; generators for model and report; path parameters; cache newer than the data; preflight passes. | none |
| | Gates | none | Numbers reconcile; no clipped text or blank visuals in the export; no misleading encoding; contrast OK. | |
| | **Raw total** | **9.75 / 10** | | |
| | **After gates** | **9.75 / 10** | | |

**How much credit criterion 8 earns.** The user reported, relayed by another session, that the category drill-through with its back button, the category tooltip and the phone layouts all work, and those pages were not changed this round. I accept this as evidence that these features work, so there is no deduction for "unverified". It is second-hand and was given before the final export, and the PDF cannot show interaction, so I did not award the full point. Even on the user's report there is one rubric item the PDF does not show: a reset (clear filters) option. Together these keep criterion 8 at 0.75. If the report has a clear-filters control that sits off the exported pages, or the user confirms the interactions on the final build and a screenshot is saved, this becomes 1.0 and the total 10.

**Top fixes**
1. Add a Clear filters button (bookmark) on pages 1 to 3 (criterion 8, +0.25 together with item 2).
2. Capture drill-through, tooltip and mobile-layout screenshots from the final build into `docs/review/`.
3. Optional polish: fill or shrink the empty space in the page 3 to 5 text panels, add a unit to the forecast axis.

**Outside the rubric:** the Tabular Editor BPA warnings that remain (calculated tables, Power Query steps, date-typed relationship keys, date format strings) are accepted exceptions, not failures.
