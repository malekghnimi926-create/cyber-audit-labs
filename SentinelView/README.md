# SentinelView

Question I investigated: Which login events deserve an investigation?

Synthetic data and assumptions: 10,000 synthetic login events. Timestamps are assumed to be local time. success = 1 is a successful login and disabled = 1 is a disabled account.

Starter materials vs. my own work: The starter provided events.csv and an app.py skeleton that displays 10 rows. I wrote the 3 SQL rules (S1-S3), the filters, the chart, the CSV export and the chronological report.

How to install and run (requirements.txt is in the repository root):

    py -3.12 -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    .venv\Scripts\python.exe -m streamlit run SentinelView/app.py

Rules and severity rationale:

- S1 High: third failed login (success = 0) by the same user in the same fixed 5-minute window. One alert per user and window.
- S2 Medium: successful login between 22:00 and 05:59. This can be a normal night shift, so it is only Medium.
- S3 High: successful login on a disabled account (disabled = 1). A disabled account should not be able to log in.

Verified results:

- Total findings: 3251 (one row per rule match).
- Distinct event IDs: 3174 (one event can match several rules).
- Findings per rule: S2 2934, S3 217, S1 100.
- check.py output: PASS: all expected findings match.

Tests, limitations and next improvement:

- check.py compares results.csv with the expected findings: PASS on this synthetic data.
- The check only validates this dataset, not other cases.
- Fixed 5-minute windows can miss three failures split across two windows (for example 08:03, 08:04 and 08:06).
- Timestamps are assumed to be local time, so a night shift can create false positives for S2
- Next improvement: use a sliding window for S1 and add test events for edge cases

Screenshots and one worked example:

![Overview of the SentinelView app](screenshot_overview.png)

Worked example: event E00144 (user U0037, 2026-12-01T10:24) is a successful login (success = 1) on a disabled account (disabled = 1), so it appears as one High finding (S3). The same user has other events with disabled = 1 on later days, so the flag may be wrong or a service may still use the account. Needs confirmation with IT.
