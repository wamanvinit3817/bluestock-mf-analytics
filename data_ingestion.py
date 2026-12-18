"""Inspect supplied Bluestock mutual fund CSV datasets and AMFI code coverage."""
from pathlib import Path
import pandas as pd

DATA = Path(__file__).parent / "data" / "raw"
FILES = sorted(p for p in DATA.glob("*.csv") if not p.name.startswith(("mfapi_", "live_nav_")))
frames = {}
for path in FILES:
    try:
        df = pd.read_csv(path)
        frames[path.name] = df
        print(f"\n{'='*80}\n{path.name}\nshape: {df.shape}\ndtypes:\n{df.dtypes}\nhead:\n{df.head()}")
        anomalies = []
        if df.empty: anomalies.append("empty dataset")
        if df.columns.duplicated().any(): anomalies.append("duplicate column names")
        if df.isna().any().any(): anomalies.append(f"missing cells={int(df.isna().sum().sum())}")
        if df.duplicated().any(): anomalies.append(f"duplicate rows={int(df.duplicated().sum())}")
        print("anomalies:", "; ".join(anomalies) if anomalies else "none detected by basic checks")
    except Exception as exc:
        print(f"ERROR reading {path.name}: {exc}")

master = next((d for n,d in frames.items() if "fund_master" in n.lower()), None)
nav = next((d for n,d in frames.items() if "nav_history" in n.lower()), None)
if master is not None:
    for col in master.columns:
        if any(k in col.lower() for k in ("house", "category", "sub", "risk")):
            print(f"\nUnique {col}: {sorted(master[col].dropna().astype(str).unique())}")
if master is not None and nav is not None:
    def code_col(df):
        return next((c for c in df.columns if "code" in c.lower() and ("scheme" in c.lower() or "amfi" in c.lower())), None)
    mc, nc = code_col(master), code_col(nav)
    if mc and nc:
        m = set(master[mc].dropna().astype(str).str.replace(r"\.0$", "", regex=True))
        n = set(nav[nc].dropna().astype(str).str.replace(r"\.0$", "", regex=True))
        print(f"AMFI coverage: fund_master codes={len(m)}, nav_history codes={len(n)}, missing from nav_history={sorted(m-n)}")
    else:
        print("AMFI coverage not computed: could not infer scheme code columns")
