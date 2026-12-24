# Bank Statement Analytics

End-to-end analysis of 2,578 real SBI bank transactions (20 Jan 2025 to 24 Dec 2026), from raw statement to Power BI dashboard.

**Tools:** Python (pandas), SQL (SQLite), Power BI (data modelling, DAX)

## Dashboard

### Overview
![Overview](images/overview.png)

### Spending patterns
![Patterns](images/patterns.png)

## Key findings
- Payments above ₹1,000 are only 3% of debits but 67% of money spent.
- Payments of ₹50 or less are 57% of debits but under 6% of money spent.
- 52% of spending happens in the first 10 days of the month.
- The top 10 payees take 63% of UPI spend to named payees.
- Rent and stay is the largest identified purpose (16%).

Self transfers and investments are excluded from these figures.

## Pipeline
1. **Check** (`1_check.py`): size, column types, missing values.
2. **Clean** (`2_clean.py`): fix types, restore the minus sign on 5 overdrawn balances, and verify the running balance on every row (0 mismatches).
3. **Explore** (`3_explore.py`): find the narration patterns.
4. **Parse** (`4_parse.py`): extract payment mode, payee and bank from the narration text.
5. **Label** (`5_payees.py`): create a payee list for manual labelling.
6. **Categorise** (`6_categorise.py`): manual labels, merchant keywords, UPI ID patterns and payment behaviour.
7. **Analyse** (`8_sql.py`): 20 SQL queries using CTEs and window functions.
8. **Visualise:** a star schema (one fact table, date and category dimensions), DAX measures and a two-page dashboard.

## Run it on your own statement
1. Install the libraries: `pip install pandas numpy`
2. Save your transactions as `data/bank_stmnts.csv` with these columns:
   `Date, Details, Ref No/Cheque No, Debit, Credit, Balance`
3. Run the scripts in order: `python 2_clean.py`, `4_parse.py`, `5_payees.py`, `6_categorise.py`, `8_sql.py`.
4. Optionally, fill the `Category` column in `data/payees.csv` and run step 6 again.

## Limitations
- Categories are estimates. A bank statement does not show what a payment to a person was for.
- About 45% of spending is transfers with people, with no known purpose.
- Money in includes transfers from people, so it is not all income.
- The narration parser is written for SBI's format.

## Privacy
Statements, processed data and the Power BI file are not included in this repository.
