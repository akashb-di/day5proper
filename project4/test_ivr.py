"""
Simulate the full IVR flow locally without needing Plivo.
Tests: answer → press 1, press 2, press 3, invalid input, call history.
"""

import requests

BASE_URL = "http://localhost:5003"


def test_call(digit, caller="+1234567890", call_uuid=None):
    import uuid
    call_uuid = call_uuid or str(uuid.uuid4())

    print(f"\n{'='*60}")
    print(f"CALL: {caller} | Pressing digit: {digit} | UUID: {call_uuid[:8]}...")
    print(f"{'='*60}")

    # Step 1: Answer
    print("\n[1] Hitting /answer ...")
    resp = requests.post(f"{BASE_URL}/answer", data={
        "From": caller,
        "To": "+0987654321",
        "CallUUID": call_uuid,
    })
    print(f"    Status: {resp.status_code}")
    print(f"    XML: {resp.text.strip()[:200]}...")

    # Step 2: Handle input
    print(f"\n[2] Hitting /handle-input with digit={digit} ...")
    resp = requests.post(f"{BASE_URL}/handle-input", data={
        "Digits": digit,
        "CallUUID": call_uuid,
        "From": caller,
    })
    print(f"    Status: {resp.status_code}")
    print(f"    XML: {resp.text.strip()}")

    return call_uuid


# Test all menu options
test_call("1")  # Sales
test_call("2")  # Support
test_call("3")  # Caller ID
test_call("9")  # Invalid

# Test call history
caller = "+1234567890"
print(f"\n{'='*60}")
print(f"CALL HISTORY for {caller}")
print(f"{'='*60}")
resp = requests.get(f"{BASE_URL}/call-history/{caller}")
for log in resp.json():
    print(f"  ID: {log['id']} | Status: {log['call_status']} | {log['created_at']}")

print("\nVerify Redis sessions:")
print("  redis-cli KEYS 'call:*'")
print("\nVerify PostgreSQL:")
print("  Check call_logs table in DBeaver")
