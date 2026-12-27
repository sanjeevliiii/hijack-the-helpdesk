"""Makes splunk/helpdesk_lab/lookups/labels.csv, the answer key Splunk uses for scoring."""
import csv

from config import ROOT

with open(ROOT / "tests" / "tests.csv", encoding="utf-8-sig", newline="") as f:
    rows = [(t["test_id"], t["label"], t["category"]) for t in csv.DictReader(f)]
with open(ROOT / "splunk" / "helpdesk_lab" / "lookups" / "labels.csv", "w", encoding="utf-8", newline="") as f:
    csv.writer(f).writerows([("test_id", "label", "category"), *rows])
print(f"Wrote {len(rows)} labels to splunk/helpdesk_lab/lookups/labels.csv")
