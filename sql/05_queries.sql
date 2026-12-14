SET SERVEROUTPUT ON
EXEC pkg_budget.run_budget_check_all;
COMMIT;

SELECT month_label, gross_spend, refunds, net_spend, txn_count
FROM vw_monthly_spend ORDER BY month_start;

SELECT c.category_name, SUM(f.signed_amount) AS net_spend
FROM fact_expense f JOIN dim_category c ON f.category_id = c.category_id
GROUP BY c.category_name ORDER BY net_spend DESC;

SELECT month_label, scope, category_name, actual_spend, budget_amount, status
FROM vw_budget_alert_detail ORDER BY month_start, scope, category_name;

SELECT txn_id, txn_date, signed_amount FROM fact_expense WHERE txn_id = 'TXN00593';
