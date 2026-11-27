"""Builds and executes the analysis notebooks (toolkit template v1.2.0, RetailPulse books) from the cell scripts in analysis/_cells/.

    python analysis/_make_notebooks.py            # build + execute every notebook (outputs saved, charts written to <docs>/eda and <docs>/ds)
    python analysis/_make_notebooks.py --no-exec  # only (re)write the .ipynb files
    python analysis/_make_notebooks.py 02 05      # only notebooks whose number is listed

A cell script is plain Python: a line `# %%` starts a code cell, `# %% [markdown]` starts a markdown cell whose lines are written as `# text`.
Settings: config.json (or ANALYSIS_CONFIG=path). Needs: nbformat, nbclient, ipykernel, seaborn, pandas, scipy, statsmodels, scikit-learn, matplotlib.
"""
import re
import sys
from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

HERE = Path(__file__).resolve().parent
CELLS = HERE / "_cells"
BOOKS = {   # RetailPulse: 00-04 migrated from the v1.0 generators; 05-06 added for the complete-analysis standard
    "00_load_clean": ["00_load_clean.py"],
    "01_audit": ["01_audit.py"],
    "02_eda": ["02_eda.py"],
    "03_forecast": ["03_forecast.py"],
    "04_customer_models": ["04_customer_models.py"],
    "05_data_science": ["05_data_science.py"],
    "06_deep_dives": ["06a_rca_bridge.py", "06b_rfm_basket_stock.py", "06c_tests.py"],
}


def parse(text):
    cells, kind, buf = [], None, []

    def flush():
        if kind is None:
            return
        body = "\n".join(buf).strip("\n")
        if not body.strip():
            return
        if kind == "md":
            body = "\n".join(re.sub(r"^# ?", "", ln) for ln in body.split("\n"))
            cells.append(nbf.v4.new_markdown_cell(body))
        else:
            cells.append(nbf.v4.new_code_cell(body))

    for ln in text.split("\n"):
        if ln.startswith("# %%"):
            flush()
            kind, buf = ("md" if "[markdown]" in ln else "code"), []
        else:
            buf.append(ln)
    flush()
    return cells


def build(name, files):
    book = nbf.v4.new_notebook()
    book.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    for f in files:
        book.cells += parse((CELLS / f).read_text(encoding="utf-8"))
    return book


def main(argv):
    execute = "--no-exec" not in argv
    pick = [a for a in argv if not a.startswith("--")]
    for name, files in BOOKS.items():
        if pick and name[:2] not in pick:
            continue
        book = build(name, files)
        path = HERE / f"{name}.ipynb"
        if execute:
            print(f"executing {name} ({len(book.cells)} cells) ...", flush=True)
            NotebookClient(book, timeout=1200, kernel_name="python3", resources={"metadata": {"path": str(HERE)}}).execute()
        nbf.write(book, path)
        print("wrote", path.name, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
