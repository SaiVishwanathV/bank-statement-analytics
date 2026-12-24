import re
import sqlite3

import pandas as pd

QUERIES = """
-- name: 01 Overall summary
SELECT COUNT(*) AS txns, MIN(Date) AS first_date, MAX(Date) AS last_date,
       ROUND(SUM(Debit)) AS money_out, ROUND(SUM(Credit)) AS money_in
FROM real_txn;

-- name: 02 Yearly summary
SELECT strftime('%Y', Date) AS year, COUNT(*) AS txns,
       ROUND(SUM(Debit)) AS money_out, ROUND(SUM(Credit)) AS money_in
FROM real_txn GROUP BY year ORDER BY year;

-- name: 03 Monthly cash flow
SELECT strftime('%Y-%m', Date) AS month, ROUND(SUM(Credit)) AS money_in,
       ROUND(SUM(Debit)) AS money_out, ROUND(SUM(Credit) - SUM(Debit)) AS net
FROM real_txn GROUP BY month ORDER BY month;

-- name: 04 Month over month change in spend
WITH m AS (
  SELECT strftime('%Y-%m', Date) AS month, SUM(Debit) AS spent
  FROM real_txn GROUP BY month)
SELECT month, ROUND(spent) AS spent,
       ROUND(100.0 * (spent - LAG(spent) OVER (ORDER BY month))
             / NULLIF(LAG(spent) OVER (ORDER BY month), 0), 1) AS change_pct
FROM m ORDER BY month;

-- name: 05 Running total of spend by month
WITH m AS (
  SELECT strftime('%Y-%m', Date) AS month, SUM(Debit) AS spent
  FROM real_txn GROUP BY month)
SELECT month, ROUND(spent) AS spent,
       ROUND(SUM(spent) OVER (ORDER BY month)) AS running_total
FROM m ORDER BY month;

-- name: 06 Three month moving average
WITH m AS (
  SELECT strftime('%Y-%m', Date) AS month, SUM(Debit) AS spent
  FROM real_txn GROUP BY month)
SELECT month, ROUND(spent) AS spent,
       ROUND(AVG(spent) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)) AS avg_3m
FROM m ORDER BY month;

-- name: 07 Spend by category with share
SELECT Category, COUNT(*) AS txns, ROUND(SUM(Debit)) AS spent,
       ROUND(100.0 * SUM(Debit) / SUM(SUM(Debit)) OVER (), 1) AS pct
FROM real_txn WHERE Debit > 0 GROUP BY Category ORDER BY spent DESC;

-- name: 08 Average and largest payment per category
SELECT Category, ROUND(AVG(Debit)) AS average, MAX(Debit) AS largest
FROM real_txn WHERE Debit > 0 GROUP BY Category ORDER BY average DESC;

-- name: 09 Top category in each month
WITH c AS (
  SELECT strftime('%Y-%m', Date) AS month, Category, SUM(Debit) AS spent
  FROM real_txn WHERE Debit > 0 GROUP BY month, Category),
r AS (
  SELECT *, RANK() OVER (PARTITION BY month ORDER BY spent DESC) AS rnk FROM c)
SELECT month, Category, ROUND(spent) AS spent FROM r WHERE rnk = 1 ORDER BY month;

-- name: 10 Spend by weekday
SELECT CASE strftime('%w', Date) WHEN '0' THEN 'Sun' WHEN '1' THEN 'Mon' WHEN '2' THEN 'Tue'
       WHEN '3' THEN 'Wed' WHEN '4' THEN 'Thu' WHEN '5' THEN 'Fri' ELSE 'Sat' END AS day,
       COUNT(*) AS txns, ROUND(SUM(Debit)) AS spent, ROUND(AVG(Debit)) AS average
FROM real_txn WHERE Debit > 0 GROUP BY day ORDER BY MIN(strftime('%w', Date));

-- name: 11 Weekend vs weekday
SELECT CASE WHEN strftime('%w', Date) IN ('0','6') THEN 'Weekend' ELSE 'Weekday' END AS day_type,
       ROUND(SUM(Debit) / COUNT(DISTINCT Date)) AS spend_per_active_day,
       ROUND(1.0 * COUNT(*) / COUNT(DISTINCT Date), 1) AS payments_per_active_day
FROM real_txn WHERE Debit > 0 GROUP BY day_type;

-- name: 12 Start, middle and end of month
SELECT CASE WHEN CAST(strftime('%d', Date) AS INTEGER) <= 10 THEN '1. days 1-10'
            WHEN CAST(strftime('%d', Date) AS INTEGER) <= 20 THEN '2. days 11-20'
            ELSE '3. days 21-31' END AS part,
       COUNT(*) AS txns, ROUND(SUM(Debit)) AS spent
FROM real_txn WHERE Debit > 0 GROUP BY part ORDER BY part;

-- name: 13 Payment size buckets
SELECT CASE WHEN Debit <= 50 THEN '1. up to 50' WHEN Debit <= 200 THEN '2. 51-200'
            WHEN Debit <= 1000 THEN '3. 201-1000' ELSE '4. above 1000' END AS size,
       COUNT(*) AS txns, ROUND(SUM(Debit)) AS spent
FROM real_txn WHERE Debit > 0 GROUP BY size ORDER BY size;

-- name: 14 Ten highest spending days
SELECT Date, COUNT(*) AS payments, ROUND(SUM(Debit)) AS spent
FROM real_txn WHERE Debit > 0 GROUP BY Date ORDER BY spent DESC LIMIT 10;

-- name: 15 Unusually large payments (over 5x their category average)
WITH x AS (
  SELECT Date, Category, Debit, AVG(Debit) OVER (PARTITION BY Category) AS cat_avg
  FROM real_txn WHERE Debit > 0)
SELECT Date, Category, Debit, ROUND(cat_avg) AS category_average
FROM x WHERE Debit > 5 * cat_avg ORDER BY Debit DESC LIMIT 15;

-- name: 16 Longest gaps between payments
WITH d AS (SELECT DISTINCT Date FROM real_txn WHERE Debit > 0),
g AS (SELECT Date, julianday(Date) - julianday(LAG(Date) OVER (ORDER BY Date)) - 1 AS gap FROM d)
SELECT Date AS resumed_on, CAST(gap AS INTEGER) AS days_without_payment
FROM g WHERE gap > 0 ORDER BY gap DESC LIMIT 5;

-- name: 17 Repeat payees per category
WITH p AS (
  SELECT Category, Payee, COUNT(*) AS n, SUM(Debit) AS spent
  FROM real_txn WHERE Debit > 0 AND Payee IS NOT NULL GROUP BY Category, Payee)
SELECT Category, COUNT(*) AS payees, SUM(n >= 5) AS repeat_payees,
       ROUND(100.0 * SUM(CASE WHEN n >= 5 THEN spent ELSE 0 END) / SUM(spent), 1) AS repeat_spend_pct
FROM p GROUP BY Category ORDER BY payees DESC;

-- name: 18 How concentrated spending is
WITH p AS (
  SELECT Payee, SUM(Debit) AS spent FROM real_txn
  WHERE Debit > 0 AND Payee IS NOT NULL GROUP BY Payee),
r AS (SELECT spent, ROW_NUMBER() OVER (ORDER BY spent DESC) AS rn FROM p)
SELECT ROUND(100.0 * SUM(CASE WHEN rn <= 10 THEN spent ELSE 0 END) / SUM(spent), 1) AS top10_payees_pct,
       COUNT(*) AS total_payees
FROM r;

-- name: 19 Days with a low closing balance
WITH last AS (
  SELECT Date, Balance, ROW_NUMBER() OVER (PARTITION BY Date ORDER BY rowid DESC) AS rn FROM txn)
SELECT strftime('%Y-%m', Date) AS month, COUNT(*) AS days_below_500
FROM last WHERE rn = 1 AND Balance < 500 GROUP BY month ORDER BY month;

-- name: 20 Payment modes
SELECT Mode, COUNT(*) AS txns, ROUND(SUM(Debit)) AS money_out, ROUND(SUM(Credit)) AS money_in
FROM txn GROUP BY Mode ORDER BY txns DESC;
"""

con = sqlite3.connect("data/bank.db")
pd.read_csv("data/categorised.csv").to_sql("txn", con, if_exists="replace", index=False)

# real_txn leaves out money moved between your own accounts and investments
con.executescript("""
DROP VIEW IF EXISTS real_txn;
CREATE VIEW real_txn AS
SELECT * FROM txn WHERE Category NOT IN ('Self Transfer', 'Investments');
""")

blocks = re.split(r"^-- name: ", QUERIES, flags=re.M)[1:]

for block in blocks:
    title, query = block.split("\n", 1)
    print(f"\n=== {title} ===")
    print(pd.read_sql(query, con).to_string(index=False))

con.close()
