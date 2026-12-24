# Bank Statement Data Analytics

Analytics and dashboarding on my real SBI bank statement data.

**Tools:** Python (pandas), SQL (SQLite), Power BI

## Data preparation
Downloaded the statements from SBI YONO, removed personal details and summaries, and combined the transactions into one CSV file.

## Step 1: Initial check
Checked the size, column types and blank values.

- 2,578 rows, 6 columns
- `Balance` was read as text and needed converting
- Each row has either a debit or a credit

## Step 2: Cleaning
Fixed data types and spacing, then verified every running balance.

- 1,852 debits and 726 credits
- Date range: 20 Jan 2025 to 24 Dec 2026
- Restored the minus sign on 5 overdrawn balances
- Balance mismatches: 7 before the fix, 0 after

## Step 3: Narration parsing
Extracted payment mode, payee and bank from the transaction text.

- UPI: 2,552 transactions (99%)
- Others: 26 (interest, reversals, NEFT, cash, charges)
- All UPI rows have a payee, 506 unique payees

## Step 4: Categorisation
Used my manual labels, merchant keywords, UPI ID patterns and payment behaviour. These categories are estimates.

## Step 5: SQL analysis
Ran 20 queries in SQLite. Self transfers and investments are excluded (except in the payment mode and low balance queries).

| Summary | Value |
|---|---|
| Transactions | 2,514 |
| Money out | ₹5,01,256 |
| Money in | ₹5,31,724 |
| Spend in 2025 (from 20 Jan) | ₹2,82,440 |
| Spend in 2026 (to 24 Dec) | ₹2,18,816 |

| Top categories | Spent | Share |
|---|---|---|
| Transfers with People | ₹2,24,845 | 44.9% |
| Rent & Stay | ₹81,100 | 16.2% |
| Local Merchants | ₹52,369 | 10.4% |
| Other Payments | ₹37,186 | 7.4% |
| Friends & Family | ₹32,850 | 6.6% |
| Small Payments | ₹22,436 | 4.5% |

## Key findings
1. Payments above ₹1,000 are 3% of debits but 67% of spend.
2. Payments of ₹50 or less are 57% of debits but under 6% of spend.
3. 52% of spend happens in days 1-10 of the month.
4. The top 10 payees take 63% of UPI spend to named payees.
5. Rent & Stay is the largest identified purpose (16%).
6. On 364 days with transactions, the day ended below ₹500.

## Limitations
- Bank data does not show what a payment to a person was for.
- Money in includes transfers from people, so it is not all income.
- Weekday and yearly comparisons are affected by a few large payments.
- Two ₹6,500 payments may be wrongly categorised (to be checked).

## Next step
Build the Power BI dashboard from `data/categorised.csv`.