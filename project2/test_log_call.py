"""
Send fake call data to /log-call endpoint.

Usage:
    python3 test_log_call.py
"""

import requests

BASE_URL = "http://localhost:5001"

fake_calls = [
    {"caller_number": "+1234567890", "called_number": "+0987654321", "call_status": "completed"},
    {"caller_number": "+1112223333", "called_number": "+4445556666", "call_status": "missed"},
    {"caller_number": "+9998887777", "called_number": "+6665554444", "call_status": "failed"},
]

for call in fake_calls:
    response = requests.post(f"{BASE_URL}/log-call", json=call)
    print(f"Status: {response.status_code} | Response: {response.json()}")

print("\nFetching all call logs...")
response = requests.get(f"{BASE_URL}/call-logs")
for log in response.json():
    print(f"  ID: {log['id']} | {log['caller_number']} -> {log['called_number']} | {log['call_status']} | {log['created_at']}")
