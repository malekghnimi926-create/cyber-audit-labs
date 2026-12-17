from pathlib import Path
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st

root = Path(__file__).parent
data = pd.read_csv(root / "accounts.csv", keep_default_na=False)
db = sqlite3.connect(":memory:")
data.to_sql("records", db, index=False)
st.title("AccessGuard | Synthetic lab")
st.dataframe(pd.read_sql("SELECT * FROM records LIMIT 10", db))
st.dataframe(pd.read_sql("""SELECT department, COUNT(*) AS total
FROM records GROUP BY department""", db))
st.dataframe(pd.read_sql("""SELECT COUNT(*) AS total_accounts,COUNT(DISTINCT id) AS distinct_ids
FROM records""", db))
# TODO: implement one rule at a time. Keep one row per finding.
findings = pd.read_sql("""
SELECT id, 'A1' AS rule, 'High' AS severity
FROM records
WHERE active = 1 AND left_company = 1  UNION ALL
SELECT id, 'A2' AS rule, 'Medium' AS severity
FROM records
WHERE active = 1 AND idle_days > 90 UNION ALL
SELECT id, 'A3' AS rule, 'Medium' AS severity
FROM records
WHERE active = 1 AND extra_access = 1 AND exception_until = ''
UNION ALL
SELECT id, 'A4' AS rule, 'High' AS severity
FROM records
WHERE active = 1 AND admin = 1 AND admin_allowed = 0 UNION ALL
SELECT id, 'A5' AS rule, 'High' AS severity
FROM records
WHERE active = 1 AND can_create = 1 AND can_approve = 1
UNION ALL
SELECT id, 'A6' AS rule, 'Medium' AS severity
FROM records
WHERE active = 1 AND extra_access = 1
  AND exception_until != ''
  AND exception_until < '2026-12-13' UNION ALL
SELECT id, 'A7' AS rule, 'Medium' AS severity
FROM records
WHERE active = 1 AND mfa = 0""", db)

st.dataframe(findings)
st.metric("Findings", len(findings))
findings.to_csv(root / "results.csv", index=False)
dept = st.selectbox("Department", ["All"] + sorted(data["department"].unique()))
sev = st.selectbox("Severity", ["All", "High", "Medium"])
view = findings.merge(data[["id", "department"]], on="id")
if dept != "All":
    view = view[view["department"] == dept]
if sev != "All":
    view = view[view["severity"] == sev]
st.dataframe(view)
st.metric("Filtered findings", len(view))
st.metric("Distinct IDs", view["id"].nunique())
st.plotly_chart(px.histogram(view, x="rule", color="severity"))
st.download_button("Export CSV", view.to_csv(index=False), "filtered_results.csv")
# TODO: add filters, chart, evidence and download button.
st.dataframe(findings[findings["id"] == "U0017"])
a1_ids = findings[findings["rule"] == "A1"]["id"]
priority = findings[findings["id"].isin(a1_ids)].groupby("id").size().sort_values(ascending=False)
st.dataframe(priority.head(10))
st.dataframe(findings[findings["id"] == "U0595"])