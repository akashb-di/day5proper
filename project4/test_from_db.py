"""
Pull call logs from Project 2's database (day4_calllog)
and simulate IVR calls through Project 4, showing XML responses.
"""

import psycopg2
import requests
import uuid

BASE_URL = "http://localhost:5003"

# Connect to Project 2's database
conn = psycopg2.connect(dbname="day4_calllog", user="akash.b", host="localhost", port=5432)
cur = conn.cursor()
cur.execute("SELECT caller_number, called_number, call_status FROM call_logs")
rows = cur.fetchall()
cur.close()
conn.close()

print(f"Fetched {len(rows)} call logs from Project 2 (day4_calllog)\n")

# Map Project 2 call_status to IVR digit
status_to_digit = {
    "completed": "1",   # Sales
    "missed": "2",      # Support
    "failed": "3",      # Caller ID
}

for caller, called, status in rows:
    digit = status_to_digit.get(status, "9")
    call_uuid = str(uuid.uuid4())

    print(f"{'='*60}")
    print(f"Caller: {caller} | Called: {called} | Status: {status} → Digit: {digit}")
    print(f"{'='*60}")

    # Hit /answer
    resp = requests.post(f"{BASE_URL}/answer", data={
        "From": caller,
        "To": called,
        "CallUUID": call_uuid,
    })
    print(f"\n/answer XML:\n{resp.text}")

    # Hit /handle-input
    resp = requests.post(f"{BASE_URL}/handle-input", data={
        "Digits": digit,
        "CallUUID": call_uuid,
        "From": caller,
    })
    print(f"/handle-input XML:\n{resp.text}")

# Show call history for all callers
print(f"\n{'='*60}")
print("CALL HISTORY (from Project 4 DB)")
print(f"{'='*60}")
for caller, _, _ in rows:
    resp = requests.get(f"{BASE_URL}/call-history/{caller}")
    logs = resp.json()
    for log in logs:
        print(f"  {log['caller_number']} → {log['called_number']} | {log['call_status']} | {log['created_at']}")
