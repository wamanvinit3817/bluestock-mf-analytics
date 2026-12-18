"""Fetch AMFI NAV histories from mfapi.in and save raw CSV snapshots."""
from pathlib import Path
import requests
import pandas as pd

OUT = Path(__file__).parent / "data" / "raw"
OUT.mkdir(parents=True, exist_ok=True)
SCHEMES = {
    "hdfc_top_100_direct": "125497",
    "sbi_bluechip": "119551",
    "icici_bluechip": "120503",
    "nippon_large_cap": "118632",
    "axis_bluechip": "119092",
    "kotak_bluechip": "120841",
}
for name, code in SCHEMES.items():
    response = requests.get(f"https://api.mfapi.in/mf/{code}", timeout=30)
    response.raise_for_status()
    payload = response.json()
    rows = payload.get("data", [])
    df = pd.DataFrame(rows)
    df.insert(0, "scheme_code", code)
    df.insert(1, "scheme_name", payload.get("meta", {}).get("scheme_name", name))
    df.to_csv(OUT / f"mfapi_{name}_{code}.csv", index=False)
    print(f"Saved {len(df)} NAV records for {name} ({code})")
