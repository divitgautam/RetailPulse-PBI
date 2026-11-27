"""Common setup for every notebook: finds the toolkit, reads config.json, configures the chart style.

    from _setup import *          # np, pd, plt, sns, the viz_style helpers, cfg, ROOT, DOCS

Settings live in config.json (or the file named by the ANALYSIS_CONFIG environment variable). Paths inside it are
relative to the analysis folder. The toolkit folder is found through TOOLKIT_DIR, ./toolkit, ../toolkit, ../_build or
the shared copy at D:/Wolf/PBI/powerbi-modelling-mcp/toolkit.
"""
import json
import os
import sys
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _c in (os.environ.get("TOOLKIT_DIR"), HERE / "toolkit", HERE.parent / "toolkit", HERE.parent / "_build",
           HERE.parent.parent / "toolkit", r"D:\Wolf\PBI\powerbi-modelling-mcp\toolkit"):
    if _c and (Path(_c) / "viz_style.py").exists():
        sys.path.insert(0, str(Path(_c)))
        break
else:
    raise FileNotFoundError("viz_style.py not found: set TOOLKIT_DIR to the toolkit folder")
warnings.filterwarnings("ignore")

CFG_PATH = Path(os.environ.get("ANALYSIS_CONFIG") or HERE / "config.json")
cfg = json.loads(CFG_PATH.read_text(encoding="utf-8"))


def _path(p):
    p = Path(p)
    return p if p.is_absolute() else (HERE / p).resolve()


ROOT = HERE.parent
DATA = _path(cfg["data_dir"])
DOCS = _path(cfg["docs_dir"])

import viz_style                                                   # noqa: E402
viz_style.configure(docs=DOCS, brand=cfg.get("brand"), accent=cfg.get("accent"), seq=cfg.get("sequential"))
from viz_style import *                                            # noqa: E402,F401,F403  (after configure: palette names are copied)
