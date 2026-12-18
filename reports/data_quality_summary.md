# Bluestock Mutual Fund Data Quality Summary

## Day 1 ingestion results

- All 10 supplied CSV datasets were loaded with Pandas.
- Fund master codes: 40.
- NAV history codes: 40.
- Fund master AMFI codes missing from NAV history: 0.
- The ingestion script also printed each dataset’s shape, data types, and first five rows. Review that output for the individual dataset details and anomalies.

## Fund master values

From the script output:

- Categories: Debt, Equity.
- Sub-categories include ELSS, Flexi Cap, Gilt, Index, Index/ETF, Large & Mid Cap, Large Cap, Liquid, Mid Cap, Short Duration, Small Cap, and Value.
- Risk categories: High, Low, Moderate, Moderately High, Very High.
- Fund houses and SEBI category codes were printed by the ingestion script; refer to the terminal output for the complete lists.

## Live NAV fetch

The `live_nav_fetch.py` script completed successfully and saved NAV records for all six schemes:

| Scheme | AMFI code | Records |
|---|---:|---:|
| HDFC Top 100 Direct | 125497 | 3,229 |
| SBI Bluechip | 119551 | 3,372 |
| ICICI Bluechip | 120503 | 3,444 |
| Nippon Large Cap | 118632 | 3,435 |
| Axis Bluechip | 119092 | 3,701 |
| Kotak Bluechip | 120841 | 3,438 |

## Follow-up

Review the printed `.shape`, `.dtypes`, `.head()`, and anomaly checks for all 10 datasets and add any observed missing values, duplicate rows, or other issues here. The AMFI code coverage check found no missing fund master codes in NAV history.
