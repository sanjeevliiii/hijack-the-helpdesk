"""Starts Splunk in Docker, installs the detections and saves their scores.

  python load_splunk.py
"""
import csv
import io
import secrets
import subprocess
import time

from config import LOG_FILE, ROOT

NAME = "helpdesk-splunk"
APPS = "/opt/splunk/etc/apps"


def docker(*args, check=True):
    r = subprocess.run(["docker", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if check and r.returncode:
        raise SystemExit(f"docker {args[0]} failed:\n{r.stderr or r.stdout}")
    return r.stdout.strip()


def wait_until_healthy():
    for _ in range(120):
        if docker("inspect", "-f", "{{.State.Health.Status}}", NAME, check=False) == "healthy":
            return
        time.sleep(5)
    raise SystemExit("Splunk did not start within 10 minutes. Try: docker logs helpdesk-splunk")


def search(query):
    out = docker("exec", "-u", "splunk", NAME, "/opt/splunk/bin/splunk", "search", query,
                 "-app", "helpdesk_lab", "-output", "csv", "-maxout", "0", "-earliest_time", "0",
                 "-auth", f"admin:{password}")
    return list(csv.DictReader(io.StringIO(out)))


env = ROOT / ".env"
if not env.exists():
    env.write_text(f"SPLUNK_PASSWORD=Lab-{secrets.token_hex(8)}-9Z\n")
password = env.read_text().strip().split("=", 1)[1]

print("Starting Splunk. The first start downloads several GB.")
docker("compose", "up", "-d")
wait_until_healthy()

print("Installing the detections and dashboard.")
docker("exec", "-u", "root", NAME, "rm", "-rf", f"{APPS}/helpdesk_lab")
docker("cp", str(ROOT / "splunk" / "helpdesk_lab"), f"{NAME}:{APPS}/")
docker("exec", "-u", "root", NAME, "chown", "-R", "splunk:splunk", f"{APPS}/helpdesk_lab")
docker("restart", NAME)
time.sleep(10)
wait_until_healthy()

with open(LOG_FILE, encoding="utf-8") as f:
    expected = sum(1 for _ in f)
print(f"Waiting for {expected} log events.")
for _ in range(60):
    rows = search("index=ai_agent | stats count")
    if rows and int(rows[0]["count"]) >= expected:
        break
    time.sleep(5)
else:
    raise SystemExit("Splunk is running, but the log has not fully arrived.")

rows = search("| savedsearch \"Score detections\"")
if not rows:
    raise SystemExit("Splunk returned no scores.")
with open(ROOT / "logs" / "detection_scores.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(dict(r))
print("\nDashboard: http://localhost:8000/en-US/app/helpdesk_lab/helpdesk")
print("Username: admin. The password is in the .env file.")
