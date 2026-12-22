from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)
SOURCES = {
    "fund_master": "1788499983024-b042c300-01_fund_master.csv",
    "nav_history": "1788499983331-4389156d-02_nav_history.csv",
    "aum_by_fund_house": "1788499984134-b0cbf625-03_aum_by_fund_house.csv",
    "monthly_sip_inflows": "1788499984405-d702a6c6-04_monthly_sip_inflows.csv",
    "category_inflows": "1788499984721-4b860901-05_category_inflows.csv",
    "industry_folio_count": "1788499985036-da4a0c4a-06_industry_folio_count.csv",
    "scheme_performance": "1788499985420-bb134abf-07_scheme_performance.csv",
    "investor_transactions": "1788499980509-304c1255-08_investor_transactions.csv",
    "portfolio_holdings": "1788499982117-e3d6ab98-09_portfolio_holdings.csv",
    "benchmark_indices": "1788499982615-f9647ab2-10_benchmark_indices.csv",
}
frames = {name: pd.read_csv(RAW / file) for name, file in SOURCES.items()}

for name, df in frames.items():
    for col in df.columns:
        if col.lower() in {"date", "launch_date", "transaction_date", "portfolio_date"}:
            df[col] = pd.to_datetime(df[col], errors="coerce")
    if name == "nav_history":
        df["amfi_code"] = pd.to_numeric(df["amfi_code"], errors="coerce").astype("Int64")
        df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
        df = df.sort_values(["amfi_code", "date"])
        df["nav"] = df.groupby("amfi_code")["nav"].ffill()
        df = df.drop_duplicates(["amfi_code", "date"], keep="last")
        df = df[df["nav"].gt(0)]
        frames[name] = df
    elif name == "investor_transactions":
        df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")
        mapping = {"sip": "SIP", "systematic investment plan": "SIP", "lumpsum": "Lumpsum", "lump sum": "Lumpsum", "redemption": "Redemption"}
        df["transaction_type"] = df["transaction_type"].astype("string").str.strip().str.casefold().map(mapping)
        df["amount_inr"] = pd.to_numeric(df["amount_inr"], errors="coerce")
        df["kyc_status"] = df["kyc_status"].astype("string").str.strip().str.title()
        valid_kyc = {"Verified", "Pending", "Rejected", "In Progress", "Incomplete"}
        df.loc[~df["kyc_status"].isin(valid_kyc), "kyc_status"] = pd.NA
        df = df[df["amount_inr"].gt(0) & df["transaction_date"].notna() & df["transaction_type"].notna()]
        frames[name] = df
    elif name == "scheme_performance":
        numeric = [c for c in df.columns if c.endswith("_pct") or c in {"alpha", "beta", "sharpe_ratio", "sortino_ratio", "aum_crore", "morningstar_rating"}]
        for col in numeric:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        df["expense_ratio_anomaly"] = ~df["expense_ratio_pct"].between(0.1, 2.5, inclusive="both")
        frames[name] = df
    for col in df.select_dtypes(include="datetime").columns:
        df[col] = df[col].dt.strftime("%Y-%m-%d")
    df.to_csv(OUT / f"{name}.csv", index=False)

schema = (ROOT / "schema.sql").read_text(encoding="utf-8")
engine = create_engine(f"sqlite:///{(ROOT / 'bluestock_mf.db').as_posix()}")
with engine.begin() as conn:
    conn.exec_driver_sql("PRAGMA foreign_keys=ON")
    for statement in schema.split(";"):
        if statement.strip():
            conn.exec_driver_sql(statement)
funds = frames["fund_master"][["amfi_code", "fund_house", "scheme_name", "category", "sub_category", "plan", "launch_date", "benchmark", "expense_ratio_pct", "risk_category"]]
funds.to_sql("dim_fund", engine, if_exists="append", index=False)
date_values = set()
for df in frames.values():
    for col in df.columns:
        if col.lower() in {"date", "launch_date", "transaction_date", "portfolio_date", "month"}:
            values = df[col].dropna().astype(str)
            date_values.update(v if len(v) == 10 else f"{v}-01" for v in values)
dates = pd.DataFrame({"date_key": sorted(date_values)})
dates["year"] = pd.to_datetime(dates["date_key"]).dt.year
dates["month"] = pd.to_datetime(dates["date_key"]).dt.month
dates["quarter"] = pd.to_datetime(dates["date_key"]).dt.quarter
dates.to_sql("dim_date", engine, if_exists="append", index=False)
frames["nav_history"].to_sql("fact_nav", engine, if_exists="append", index=False)
transactions = frames["investor_transactions"].copy()
transactions.insert(0, "transaction_id", range(1, len(transactions) + 1))
transactions.to_sql("fact_transactions", engine, if_exists="append", index=False)
frames["scheme_performance"].to_sql("fact_performance", engine, if_exists="append", index=False)
frames["aum_by_fund_house"].to_sql("fact_aum", engine, if_exists="append", index=False)
extra_tables = {"monthly_sip_inflows": "monthly_sip_inflows", "category_inflows": "category_inflows", "industry_folio_count": "industry_folio_count", "portfolio_holdings": "portfolio_holdings", "benchmark_indices": "benchmark_indices"}
for name, table in extra_tables.items():
    frames[name].to_sql(table, engine, if_exists="replace", index=False)
loaded = {"dim_fund": funds, "dim_date": dates, "fact_nav": frames["nav_history"], "fact_transactions": transactions, "fact_performance": frames["scheme_performance"], "fact_aum": frames["aum_by_fund_house"]}
with engine.connect() as conn:
    for table, df in loaded.items():
        count = conn.exec_driver_sql(f'SELECT COUNT(*) FROM "{table}"').scalar_one()
        print(f"{table}: source_cleaned={len(df)}, sqlite={count}, match={count == len(df)}")
