"""
Test the full session flow: start → get → update → get
"""

import requests

BASE_URL = "http://localhost:5002"
CALLER_ID = "caller_101"

print("1. Starting session...")
resp = requests.post(f"{BASE_URL}/start-session/{CALLER_ID}")
print(f"   Status: {resp.status_code} | {resp.json()}\n")

print("2. Getting session...")
resp = requests.get(f"{BASE_URL}/get-session/{CALLER_ID}")
print(f"   Status: {resp.status_code} | {resp.json()}\n")

print("3. Updating session step to 'ivr_menu'...")
resp = requests.put(f"{BASE_URL}/update-session/{CALLER_ID}/ivr_menu")
print(f"   Status: {resp.status_code} | {resp.json()}\n")

print("4. Getting session again (should show updated step)...")
resp = requests.get(f"{BASE_URL}/get-session/{CALLER_ID}")
print(f"   Status: {resp.status_code} | {resp.json()}\n")

print("Done! Now verify in terminal with:")
print(f"  redis-cli KEYS '*'")
print(f"  redis-cli GET session:{CALLER_ID}")
print(f"  redis-cli TTL session:{CALLER_ID}")
