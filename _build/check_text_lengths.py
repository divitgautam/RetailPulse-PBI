"""Confirms the change-line and title lengths declared in check_config.json against the live model (Desktop open).

    python _build/check_text_lengths.py            # writes _build/text_lengths.dax and runs it with `pbi dax execute`

For every dynamic title / change-line measure it takes the longest text over each slicer combination the report
allows (all, Segment, State, Segment x State, Year, Year x Segment, Category), and compares it with the bound that
build_report.py wrote to check_config.json. Exit 1 if any measure is longer than declared."""
import json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent
cfg = json.loads((HERE / "check_config.json").read_text(encoding="utf-8"))
bounds = {**cfg["delta_chars"], **cfg["title_chars"]}
names = sorted(bounds)
GROUPS = {"all": [], "seg": ["Customers[Segment]"], "state": ["Customers[State]"],
          "seg_state": ["Customers[Segment]", "Customers[State]"], "year": ["'Date'[Year]"],
          "year_seg": ["'Date'[Year]", "Customers[Segment]"], "cat": ["Products[Category]"],
          "scenario": ["Scenario[Scenario]"]}
ids = {n: f"m{i}" for i, n in enumerate(names)}
parts = []
for g, cols in GROUPS.items():
    lens = ", ".join(f'"{ids[n]}", LEN ( [{n}] )' for n in names)
    maxes = ", ".join(f'"{ids[n]}", MAXX ( t, [{ids[n]}] )' for n in names)
    src = f"SUMMARIZECOLUMNS ( {', '.join(cols)}, {lens} )" if cols else f"ROW ( {lens} )"
    parts.append(f'VAR t_{g} = {src}')
    parts[-1] += "\n" + f'VAR r_{g} = ROW ( "grp", "{g}", {maxes.replace("MAXX ( t,", f"MAXX ( t_{g},")} )'
# one EVALUATE (pbi returns only the first result set): every group's maxima stacked with UNION
dax = "EVALUATE\n" + "\n".join(parts) + "\nRETURN UNION ( " + ", ".join(f"r_{g}" for g in GROUPS) + " )"
(HERE / "text_lengths.dax").write_text(dax, encoding="utf-8")
p = subprocess.run(["pbi", "--json", "dax", "execute", "--file", str(HERE / "text_lengths.dax")], capture_output=True, text=True, encoding="utf-8")
out = p.stdout + p.stderr
longest = {}
# page 5 (forecast) only has the scenario and metric slicers; Segment syncs to pages 1-3 and State is on page 1
SCOPE = {n: {"all", "scenario"} for n in names if n.startswith("Δ F26")}
try:
    rows = json.loads(p.stdout)["rows"]   # values come back as quoted numbers
except (ValueError, KeyError):
    rows = []
for n, i in ids.items():
    vals = [float(r[f"[{i}]"]) for r in rows if r.get(f"[{i}]") not in (None, "") and r["[grp]"] in SCOPE.get(n, GROUPS)]
    if vals: longest[n] = int(max(vals))
if not longest:
    print(out[:2000]); sys.exit("could not read the query result (is Desktop open and `pbi connect` done?)")
bad = 0
for n in names:
    got = longest.get(n)
    flag = "OVER" if got is not None and got > bounds[n] else "ok" if got is not None else "n/a"
    bad += flag == "OVER"
    print(f"{flag:5} {n:28} longest {got if got is not None else '-':>4}  declared {bounds[n]}")
sys.exit(1 if bad else 0)
