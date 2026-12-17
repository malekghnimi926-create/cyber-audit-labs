# AccessGuard

Question I investigated: Which user accounts need an access review?

Synthetic data and assumptions: 1,000 synthetic accounts across 6 departments. Review date fixed at 2026-12-13. Only active accounts (active = 1) are checked.

Starter materials vs. my own work: The starter provided accounts.csv and an app.py skeleton that displays 10 rows. I wrote the 7 SQL rules (A1-A7), the filters, the chart, the CSV export and the one-page report.

How to install and run (requirements.txt is in the repository root):

    py -3.12 -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    .venv\Scripts\python.exe -m streamlit run AccessGuard/app.py 
    
    Rules and severity rationale:

- A1 High: account of a former employee is still active.
- A2 Medium: account idle for more than 90 days.
- A3 Medium: extra access with no recorded exception.
- A4 High: admin rights without approval.
- A5 High: same account can create and approve (separation of duties).
- A6 Medium: extra access whose exception has expired.
- A7 Medium: MFA is not enabled.

Tests, limitations and next improvement:

- check.py compares results.csv with the expected findings: PASS on this synthetic data.
- The check only validates this dataset, not other cases such as an exception that expires exactly on the review date.
- The review date (2026-12-13) is fixed in the code, not read from the current date.
- Next improvement: add test accounts for edge cases (90 vs 91 idle days, exception_until equal to the review date).

Screenshots and one worked example:

![Overview of the AccessGuard app](screenshot_overview.jpg)

Worked example: U0017 (Ops) matches rule A1 only (active = 1 and left_company = 1, idle_days = 17), so it appears as one High finding.