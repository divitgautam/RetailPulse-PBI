"""Builds the clean analysis tables from the source workbook, without personal fields.

    python _build/prepare.py      # writes analysis/data/{customers,products,lines,orders}.parquet (git-ignored)

Uses the same rules as the Power Query model (analysis/src/metrics.py: dedupe, stub rows, revenue statuses, discounts).
Names, emails and phones are dropped here, so no notebook can show them; birth_date stays (local only) for age bands.
_build/reconcile.py checks the headline numbers independently of this pipeline."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "analysis"))
from src.metrics import load_clean, reconcile  # noqa: E402

PII = ["first_name", "last_name", "email", "phone"]
out = ROOT / "analysis" / "data"
out.mkdir(exist_ok=True)
d = load_clean()
rec = reconcile(d["customers"], d["lines"])
assert rec["match"].all(), rec
for name in ("customers", "products", "lines", "orders"):
    t = d[name].drop(columns=[c for c in PII if c in d[name].columns])
    assert not set(PII) & set(t.columns)
    t.to_parquet(out / f"{name}.parquet", index=False)
    print(f"{name:10} {t.shape[0]:5} rows {t.shape[1]:3} columns")
print("personal fields dropped:", ", ".join(c for c in PII[:4]), "| pipeline totals match the model:", int(rec["match"].sum()), "of", len(rec))
