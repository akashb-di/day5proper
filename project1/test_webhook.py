"""
Send a POST request to the ngrok URL's /webhook-test endpoint.

Usage:
    python test_webhook.py <ngrok_url>

Example:
    python test_webhook.py https://abc123.ngrok.io
"""

import sys
import requests


def main():
    if len(sys.argv) < 2:
        print("Usage: python test_webhook.py <ngrok_url>")
        print("Example: python test_webhook.py https://abc123.ngrok.io")
        sys.exit(1)

    ngrok_url = sys.argv[1].rstrip("/")
    url = f"{ngrok_url}/webhook-test"

    payload = {
        "message": "Hello from test script!",
        "project": "day4-flask-ngrok",
        "test": True,
    }

    print(f"Sending POST to {url}")
    print(f"Payload: {payload}")

    headers = {"ngrok-skip-browser-warning": "true"}
    response = requests.post(url, json=payload, headers=headers)

    print(f"Status: {response.status_code}")
    try:
        print(f"Response: {response.json()}")
    except requests.exceptions.JSONDecodeError:
        print(f"Response (text): {response.text[:500]}")


if __name__ == "__main__":
    main()
