from pathlib import Path
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st

root = Path(__file__).parent
data = pd.read_csv(root / "events.csv", keep_default_na=False)
db = sqlite3.connect(":memory:")
data.to_sql("records", db, index=False)
st.title("SentinelView | Synthetic lab")
st.dataframe(pd.read_sql("SELECT * FROM records LIMIT 10", db))
st.dataframe(pd.read_sql("""
SELECT COUNT(*) AS total_events,
       COUNT(DISTINCT id) AS distinct_ids
FROM records
""", db))

# TODO: implement one rule at a time. Keep one row per finding.
findings = pd.read_sql("""
SELECT id, 'S3' AS rule, 'High' AS severity
FROM records
WHERE success = 1 AND disabled = 1
UNION ALL
SELECT id, 'S2' AS rule, 'Medium' AS severity
FROM records
WHERE success = 1
  AND (CAST(strftime('%H', timestamp) AS INTEGER) >= 22
       OR CAST(strftime('%H', timestamp) AS INTEGER) < 6) 
       UNION ALL
SELECT id, 'S1' AS rule, 'High' AS severity
FROM (
  SELECT id,
    ROW_NUMBER() OVER (
      PARTITION BY user_id, substr(timestamp,1,13),
                   CAST(substr(timestamp,15,2) AS INTEGER) / 5
      ORDER BY timestamp, id
    ) AS rn
  FROM records
  WHERE success = 0
)
WHERE rn = 3 """, db)
st.dataframe(findings)
st.metric("Findings", len(findings))
findings.to_csv(root / "results.csv", index=False)
view = findings.merge(data[["id", "user_id", "timestamp"]], on="id")
view["date"] = view["timestamp"].str[:10]

sev = st.selectbox("Severity", ["All", "High", "Medium"])
user = st.selectbox("User", ["All"] + sorted(view["user_id"].unique()))
date = st.selectbox("Date", ["All"] + sorted(view["date"].unique()))
if sev != "All":
    view = view[view["severity"] == sev]
if user != "All":
    view = view[view["user_id"] == user]
if date != "All":
    view = view[view["date"] == date]
st.dataframe(view)
st.metric("Filtered findings", len(view))
st.metric("Distinct event IDs", view["id"].nunique())
st.plotly_chart(px.histogram(view, x="rule", color="severity"))
st.download_button("Export CSV", view.to_csv(index=False), "filtered_results.csv")
# TODO: add filters, chart, evidence and download button.
#st.dataframe(findings.merge(data[["id", "timestamp"]], on="id").assign(date=lambda d: d["timestamp"].str[:10]).groupby("date").size())
st.dataframe(data[data["user_id"] == "U0037"].sort_values("timestamp"))