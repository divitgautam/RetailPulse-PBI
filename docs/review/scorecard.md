# Scorecard: RetailPulse-PBI

## Round 8 (29 Nov 2026, 04:09 export): 10.0 raw, 10.0 after gates

Reviewer: Claude (scorer subagent), same rubric. Change since Round 7: the Clear slicers button text now has zero top and bottom margins.

**Evidence:** all five pages of the 04:09 PDF viewed; the footers of pages 1, 2 and 3 cropped at full resolution (2400 px wide) and stacked for comparison; preflight reported as passed on this build; everything else unchanged from Round 7.

**Footer check.** On pages 1, 2 and 3 the "Clear slicers" label is complete (all letters and descenders visible), centred in its button, and the button has the same height and top edge as the five navigator buttons. The navigator labels are also complete. No clipped text, overlap or blank visual on any of the five pages.

| # | Criterion | Round 7 | Round 8 | Change |
|---|---|---|---|---|
| 1 | Purpose and message | 1.0 | 1.0 | none |
| 2 | Data trust and accuracy | 1.0 | 1.0 | none (31 of 31, footer intact) |
| 3 | KPI design | 1.0 | 1.0 | none |
| 4 | Chart choice and honesty | 1.0 | 1.0 | none |
| 5 | Layout and hierarchy | 1.0 | 1.0 | the button now matches the navigator height and top (Round 7 nit resolved) |
| 6 | Colour and accessibility | 1.0 | 1.0 | none |
| 7 | Declutter, text, formatting | 0.75 | 1.0 | clipped label fixed |
| 8 | Interaction, navigation, devices | 1.0 | 1.0 | none; first-hand evidence as in Round 7 |
| 9 | Insight and action | 1.0 | 1.0 | none |
| 10 | Model and engineering | 1.0 | 1.0 | preflight passed |
| | Gates | max 7 | none | no truncated text, misleading encoding, unreconciled number or contrast failure |
| | **Raw / after gates** | 9.75 / 7.0 | **10.0 / 10.0** | |

**Remaining non-scored nits (same as Rounds 6 and 7, judged not material):** forecast y-axis has no unit on the axis (unit is in the subtitle); quarter labels on the page 1 sign-ups chart are rotated; text and table panels on pages 3 to 5 leave 20 to 25% empty space; `mobile.png` and `drillthrough.png` predate the last rebuild (button and tooltip changes only), and the phone view shows only the top of page 2; the custom tooltip page is deliberately removed because this Desktop build does not render it (standard tooltip and right-click drill-through are used and labelled).

---

## Round 7 (29 Nov 2026): 9.75 raw, capped at 7.0 by the text-clipping gate

Reviewer: Claude (scorer subagent), rubric `D:\Wolf\PBI\_knowledge\dashboard_scorecard.md` (v1).

**Evidence:** PDF of 29 Nov 04:00 (pages 1 and 2 viewed, page 1 footer cropped at full resolution; pages 3 to 5 not re-viewed, and the Clear slicers button on page 3 is assumed identical to pages 1 and 2); first-hand Desktop screenshots `docs/review/drillthrough.png` and `docs/review/mobile.png`; the user's first-hand confirmation that Clear slicers resets the slicers; preflight re-run (model lint, BPA, Tabular Editor BPA, layout check, cache: all PASSED); reconciliation 31 of 31 (from the brief, unchanged); the pages folder now has 6 pages (the tooltip page is gone).

| # | Criterion | Score | Evidence | Remaining gap and fix |
|---|---|---|---|---|
| 1 | Purpose and message | 1.0 | Finding titles with numbers on every page, unchanged. | none |
| 2 | Data trust and accuracy | 1.0 | 31 of 31 reconcile; footer (shortened) still has source, period, refresh date 29 Nov and caveats. | none |
| 3 | KPI design | 1.0 | Change lines, targets and PPAC decomposition unchanged. | none |
| 4 | Chart choice and honesty | 1.0 | Unchanged; bars from zero, no dual axes, bands on the forecast. | none |
| 5 | Layout and hierarchy | 1.0 | Same template; no overlaps (layout check). Nit: the Clear slicers button is shorter than the navigator buttons and sits slightly lower. | give it the navigator's height and top |
| 6 | Colour and accessibility | 1.0 | Unchanged palette and contrasts. White text on the button's purple is high contrast. | none |
| 7 | Declutter, text, formatting | 0.75 | The label of the new Clear slicers button is cut off at the bottom in the exported PDF (pages 1 and 2; confirmed in a full-resolution crop): the lower half of the letters is missing. Everything else is as in Round 6. | make the button as tall as the navigator buttons (about 22 px at 1600 px width) or reduce its font and padding so the label fits; re-export |
| 8 | Interaction, navigation, devices | 1.0 | Drill-through reached by right-click, with a working-looking back button and the filter "Category is Sports", shown in `drillthrough.png` (first-hand). Phone layout in `mobile.png` is first-hand: one card per row, nothing clipped. Clear slicers confirmed first-hand by the user. Slicers have defaults and are synced; the navigator is on every page. Custom tooltip page: removed deliberately because this Desktop build does not render it (tested first-hand). The rubric asks for "tooltip pages / drillthrough"; drill-through covers that, and the standard tooltip plus the "Hover for detail" subtitle is honest about what exists, so no deduction. Caveat: both screenshots predate the last rebuild (button colour and tooltip changes only), and the phone view shows only the top of page 2. | optional: re-take `mobile.png` and `drillthrough.png` after the final rebuild |
| 9 | Insight and action | 1.0 | Unchanged. | none |
| 10 | Model and engineering | 1.0 | Preflight PASSED on the final build. | none |
| | **Raw total** | **9.75 / 10** | | |
| | Gate | page text truncated: **max 7** | The Clear slicers label is visibly clipped in the export of pages 1 and 2. | |
| | **After gates** | **7.0 / 10** | | |

**Honest reading.** The gate is applied literally because the rubric says text that is truncated caps the score at 7, and this is the final export. The defect is one button label, not a content problem; once the button is resized and the PDF re-exported with no clipped text, the score returns to 9.75 raw. Criterion 7 would then be 1.0 and the total 10.0 if the nits (axis unit on the forecast chart, rotated quarter labels on page 1) are accepted as non-material, as in Round 6.

**Fixes, in order**
1. Resize the Clear slicers button (height and top to match the navigator buttons) so the label shows in full; re-export the PDF and check pages 1 to 3 (lifts the cap from 7 to about 9.75 to 10).
2. Re-take `mobile.png` and `drillthrough.png` after that rebuild (evidence hygiene only).
3. Optional: unit on the forecast axis; fill or shrink empty panel space on pages 3 to 5.

---

## Round 6 (29 Nov 2026, earlier): 9.75 / 10

Reviewer: Claude (scorer subagent), rubric `D:\Wolf\PBI\_knowledge\dashboard_scorecard.md` (v1). Previous round: 9.75.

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
