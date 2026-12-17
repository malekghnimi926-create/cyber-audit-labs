import csv,hashlib,json,collections
from pathlib import Path
with Path(__file__).with_name("results.csv").open(encoding="utf-8-sig") as f:
 rows=[(r["id"],r["rule"],r["severity"]) for r in csv.DictReader(f)]
print(collections.Counter(x[1] for x in rows))
assert hashlib.sha256(json.dumps(sorted(rows)).encode()).hexdigest()=="dd7c59aa0dfb74f7e112625017350540d81eb2122a6db911fbbb0dac5a8ce25d", "Check ids, rules, severity and duplicates"
print("PASS: all expected findings match")
