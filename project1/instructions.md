# Project 1: Basic Flask Server with ngrok

## Overview
A simple Flask server with a health check endpoint and a webhook test endpoint, exposed to the internet via ngrok.

## Files
- `app.py` — Flask server with `/health` (GET) and `/webhook-test` (POST)
- `test_webhook.py` — Script to send POST requests to your ngrok URL
- `requirements.txt` — Python dependencies

## Setup

### 1. Install dependencies
```bash
pip3 install -r /Users/akash.b/week1/day4/project1/requirements.txt
```

### 2. Start the Flask server
```bash
python3 /Users/akash.b/week1/day4/project1/app.py
```
You should see:
```
* Running on http://0.0.0.0:5000
```

### 3. Test locally
Open a new terminal:
```bash
# Health check
curl -s http://localhost:5000/health

# Webhook test
curl -s -X POST http://localhost:5000/webhook-test -H "Content-Type: application/json" -d '{"test": "hello"}'
```

### 4. Start ngrok
Open another terminal:
```bash
ngrok http 5000
```
Copy the forwarding URL (e.g. `https://xyz.ngrok-free.dev`)

### 5. Test via ngrok
```bash
python3 /Users/akash.b/week1/day4/project1/test_webhook.py https://xyz.ngrok-free.dev
```

Or manually with curl:
```bash
curl -s -X POST https://xyz.ngrok-free.dev/webhook-test -H "Content-Type: application/json" -H "ngrok-skip-browser-warning: true" -d '{"message": "hello from ngrok"}'
```

## Verification Checklist
- [ ] Flask server running on port 5000
- [ ] `GET /health` returns `{"status": "ok"}`
- [ ] `POST /webhook-test` returns `{"received": true}`
- [ ] ngrok tunnel active
- [ ] POST via ngrok URL received by local Flask (check Flask terminal for logged data)

## Ports Used
- Flask: `5000`
- ngrok: tunnels to `5000`

## Notes
- The `ngrok-skip-browser-warning` header is needed for programmatic requests on ngrok free tier
- Check the Flask terminal to see logged webhook data
- ngrok URL changes every time you restart it (free tier)
