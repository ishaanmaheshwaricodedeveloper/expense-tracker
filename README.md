# Personal Expense Tracker and Budget Dashboard

Project 09 • Banking and finance

Which months went over budget, and where did the money go? This project uses a sample of personal expenses in INR for 2025. Python cleans the transactions, Oracle checks spending limits, and Power BI shows monthly and category totals.

[Demo video](docs/demo.mp4) · [Database diagram](docs/schema.png) · [Data quality and findings](docs/report.md)

## Run the sample

From the project folder, use Python 3.10 or later.

```sh
python -m pip install -r requirements.txt
python expenses.py
python -m unittest test_expenses
```

The script reads the supplied CSV without overwriting it. Check [monthly.csv](data/processed/monthly.csv) for the difference between each month's net spend and its reference total.

## Oracle

Use an empty project schema on Oracle 12c or later. Open [sql/run.sql](sql/run.sql) in SQL Developer and use Run Script (F5). It creates the tables, loads the sample, installs the budget package and views, and checks the totals and alerts. The setup creates permanent objects and commits the sample data.

To repeat the budget check after setup, run 05_queries.sql and 06_check.sql. The package replaces the alerts for each month before calculating them again.

## Power BI

Open [Expenses.pbip](powerbi/Expenses.pbip) in Power BI Desktop with project support enabled. Keep both adjacent folders together. Choose Refresh to load the embedded sample. Select a month or category, then use the line chart's drill controls to see individual days. Clear the filters to see the overall monthly limit.

The report uses the same 596 transactions as the SQL load. Both are fixed snapshots of the supplied sample. After checking the charts, use File > Save As and choose Power BI Desktop file (.pbix) to export the dashboard.

## Measures

| Measure | Calculation |
| --- | --- |
| Gross spend | Sum of expenses before refunds |
| Net spend | Gross spend minus refunds |
| Category share | Category net spend divided by the selected total |
| Budget difference | Net spend minus the applicable limit |
| Budget status | BREACH above the limit, WARNING from 90% through 100%, otherwise OK |

The overall limit is ₹26,000 per month. Category limits are checked separately.
