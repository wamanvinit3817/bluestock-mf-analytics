# Data Dictionary — Bluestock Mutual Fund Analytics

The cleaned CSV files in `data/processed/` retain source column names and order. Date columns are exported as ISO `YYYY-MM-DD` strings. Numeric source values are parsed as numeric values. Source files are the supplied CSVs in `data/raw/`; filename prefixes are omitted below for readability.

## Core tables

| Table | Purpose | Key and relationships | Source |
|---|---|---|---|
| `dim_fund` | Scheme reference attributes | `amfi_code` primary key | `01_fund_master.csv` |
| `dim_date` | Calendar attributes | `date_key` primary key | Dates found in supplied datasets |
| `fact_nav` | Daily NAV by scheme | `nav_id` primary key; AMFI code → `dim_fund`; date → `dim_date` | `02_nav_history.csv` |
| `fact_transactions` | Investor purchases and redemptions | `transaction_id` primary key; AMFI code → `dim_fund`; transaction date → `dim_date` | `08_investor_transactions.csv` |
| `fact_performance` | Scheme return and risk measures | AMFI code primary/foreign key → `dim_fund` | `07_scheme_performance.csv` |
| `fact_aum` | Fund-house assets under management | `aum_id` primary key; date → `dim_date` | `03_aum_by_fund_house.csv` |
| `monthly_sip_inflows` | Monthly SIP industry measures | Source columns retained | `04_monthly_sip_inflows.csv` |
| `category_inflows` | Monthly category flows | Source columns retained | `05_category_inflows.csv` |
| `industry_folio_count` | Industry folio counts | Source columns retained | `06_industry_folio_count.csv` |
| `portfolio_holdings` | Scheme securities and weights | Source columns retained | `09_portfolio_holdings.csv` |
| `benchmark_indices` | Benchmark index closes | Source columns retained | `10_benchmark_indices.csv` |

## Column definitions

| Dataset | Column | Data type | Business definition |
|---|---|---|---|
| fund_master | amfi_code | integer | AMFI mutual fund scheme identifier |
| fund_master | fund_house | text | Asset management company name |
| fund_master | scheme_name | text | Mutual fund scheme name |
| fund_master | category | text | Broad fund category |
| fund_master | sub_category | text | SEBI-style scheme subcategory |
| fund_master | plan | text | Plan type, such as Direct or Regular |
| fund_master | launch_date | date | Scheme launch date |
| fund_master | benchmark | text | Stated benchmark index |
| fund_master | expense_ratio_pct | decimal (%) | Scheme expense ratio percentage |
| fund_master | exit_load_pct | decimal (%) | Exit load percentage |
| fund_master | min_sip_amount | decimal INR | Minimum SIP investment amount |
| fund_master | min_lumpsum_amount | decimal INR | Minimum lump-sum investment amount |
| fund_master | fund_manager | text | Named scheme fund manager |
| fund_master | risk_category | text | Stated risk label |
| fund_master | sebi_category_code | text | SEBI category code provided in source |
| nav_history | amfi_code | integer | AMFI scheme identifier |
| nav_history | date | date | NAV observation date |
| nav_history | nav | decimal INR | Net asset value per unit; must be positive |
| investor_transactions | investor_id | text | Pseudonymous investor identifier |
| investor_transactions | transaction_date | date | Transaction date |
| investor_transactions | amfi_code | integer | AMFI scheme identifier |
| investor_transactions | transaction_type | category | SIP, Lumpsum, or Redemption |
| investor_transactions | amount_inr | decimal INR | Transaction amount; positive values retained |
| investor_transactions | state | text | Investor state |
| investor_transactions | city | text | Investor city |
| investor_transactions | city_tier | text | Source city tier classification |
| investor_transactions | age_group | text | Source age band |
| investor_transactions | gender | text | Source gender label |
| investor_transactions | annual_income_lakh | decimal INR lakh | Annual income in lakh rupees |
| investor_transactions | payment_mode | text | Transaction payment channel |
| investor_transactions | kyc_status | category | Normalized title-case KYC status; unsupported values become null |
| scheme_performance | return_1yr_pct, return_3yr_pct, return_5yr_pct | decimal (%) | Annualized scheme returns for stated periods |
| scheme_performance | benchmark_3yr_pct | decimal (%) | Three-year benchmark return |
| scheme_performance | alpha | decimal | Risk-adjusted excess return measure as supplied |
| scheme_performance | beta | decimal | Market sensitivity measure as supplied |
| scheme_performance | sharpe_ratio, sortino_ratio | decimal | Risk-adjusted return measures as supplied |
| scheme_performance | std_dev_ann_pct | decimal (%) | Annualized return volatility |
| scheme_performance | max_drawdown_pct | decimal (%) | Maximum peak-to-trough loss |
| scheme_performance | aum_crore | decimal INR crore | Scheme assets under management |
| scheme_performance | expense_ratio_pct | decimal (%) | Expense ratio; anomaly flag is true outside 0.1–2.5% inclusive |
| scheme_performance | morningstar_rating | integer | Source star rating |
| scheme_performance | risk_grade | text | Source scheme risk grade |
| scheme_performance | expense_ratio_anomaly | boolean | True when expense ratio is outside configured range |
| aum_by_fund_house | date | date | AUM reporting date |
| aum_by_fund_house | fund_house | text | Asset management company |
| aum_by_fund_house | aum_lakh_crore | decimal INR lakh crore | Fund-house AUM in lakh crore |
| aum_by_fund_house | aum_crore | decimal INR crore | Fund-house AUM in crore |
| aum_by_fund_house | num_schemes | integer | Number of schemes reported |
| monthly_sip_inflows | month | month | Reporting month (`YYYY-MM`) |
| monthly_sip_inflows | sip_inflow_crore | decimal INR crore | Monthly SIP contribution inflow |
| monthly_sip_inflows | active_sip_accounts_crore | decimal crore accounts | Active SIP accounts |
| monthly_sip_inflows | new_sip_accounts_lakh | decimal lakh accounts | New SIP registrations |
| monthly_sip_inflows | sip_aum_lakh_crore | decimal INR lakh crore | SIP assets under management |
| monthly_sip_inflows | yoy_growth_pct | decimal (%) | Year-over-year SIP inflow growth |
| category_inflows | month | month | Reporting month |
| category_inflows | category | text | Investment category |
| category_inflows | net_inflow_crore | decimal INR crore | Net category inflow |
| industry_folio_count | month | month | Reporting month |
| industry_folio_count | total_folios_crore | decimal crore folios | Total mutual fund folios |
| industry_folio_count | equity_folios_crore, debt_folios_crore, hybrid_folios_crore, others_folios_crore | decimal crore folios | Folios by asset category |
| portfolio_holdings | amfi_code | integer | AMFI scheme identifier |
| portfolio_holdings | stock_symbol, stock_name | text | Security ticker and name |
| portfolio_holdings | sector | text | Security sector classification |
| portfolio_holdings | weight_pct | decimal (%) | Portfolio allocation percentage |
| portfolio_holdings | market_value_cr | decimal INR crore | Holding market value |
| portfolio_holdings | current_price_inr | decimal INR | Security price |
| portfolio_holdings | portfolio_date | date | Portfolio reporting date |
| benchmark_indices | date | date | Index observation date |
| benchmark_indices | index_name | text | Benchmark index name |
| benchmark_indices | close_value | decimal index points | Closing index value |

All fields use source names and meanings from the provided files. Additional raw fields should be checked in the CSV headers; this dictionary covers the supplied schemas used by the Day 2 pipeline.
