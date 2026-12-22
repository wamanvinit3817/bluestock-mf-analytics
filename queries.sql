-- 1. Top five funds by latest available AUM
SELECT scheme_name, aum_crore FROM fact_performance ORDER BY aum_crore DESC LIMIT 5;
-- 2. Average NAV by month
SELECT substr(date,1,7) AS month, amfi_code, AVG(nav) AS average_nav FROM fact_nav GROUP BY month,amfi_code ORDER BY month,amfi_code;
-- 3. SIP year-over-year growth by month
SELECT month,sip_inflow_crore,yoy_growth_pct FROM monthly_sip_inflows ORDER BY month;
-- 4. Transaction value and count by state
SELECT state,COUNT(*) AS transactions,SUM(amount_inr) AS amount_inr FROM fact_transactions GROUP BY state ORDER BY amount_inr DESC;
-- 5. Funds with expense ratio below one percent
SELECT amfi_code,scheme_name,expense_ratio_pct FROM fact_performance WHERE expense_ratio_pct<1 ORDER BY expense_ratio_pct;
-- 6. Transaction mix by transaction type
SELECT transaction_type,COUNT(*) AS transactions,SUM(amount_inr) AS amount_inr FROM fact_transactions GROUP BY transaction_type;
-- 7. Top funds by three-year return
SELECT amfi_code,scheme_name,return_3yr_pct FROM fact_performance ORDER BY return_3yr_pct DESC LIMIT 10;
-- 8. Expense ratio anomalies
SELECT amfi_code,scheme_name,expense_ratio_pct FROM fact_performance WHERE expense_ratio_anomaly=1;
-- 9. Benchmark average close by index
SELECT index_name,AVG(close_value) AS average_close FROM benchmark_indices GROUP BY index_name ORDER BY index_name;
-- 10. Portfolio sector weights by scheme
SELECT amfi_code,sector,SUM(weight_pct) AS sector_weight_pct FROM portfolio_holdings GROUP BY amfi_code,sector ORDER BY amfi_code,sector_weight_pct DESC;
