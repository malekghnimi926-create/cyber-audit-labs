import csv,hashlib,json,collections
from pathlib import Path
with Path(__file__).with_name("results.csv").open(encoding="utf-8-sig") as f:
 rows=[(r["id"],r["rule"],r["severity"]) for r in csv.DictReader(f)]
print(collections.Counter(x[1] for x in rows))
assert hashlib.sha256(json.dumps(sorted(rows)).encode()).hexdigest()=="3c67d490e70a7e3a04e98f27126a9287950fd0b733b1b71ae01fce1a65abf51a", "Check ids, rules, severity and duplicates"
print("PASS: all expected findings match")
