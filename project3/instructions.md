# Project 3: Redis Session Management

## Overview
A Flask app that uses Redis to manage call sessions with automatic expiry (TTL). Supports creating, reading, and updating sessions.

## Files
- `app.py` — Flask server with session CRUD routes
- `test_session.py` — Script to test the full session flow
- `requirements.txt` — Python dependencies

## Prerequisites
- Redis installed and running

## Setup

### 1. Start Redis (if not already running)
```bash
brew services start redis
```

Verify it's running:
```bash
redis-cli ping
```
Should return: `PONG`

### 2. Install dependencies
```bash
pip3 install -r /Users/akash.b/week1/day4/project3/requirements.txt
```

### 3. Start the Flask server
```bash
python3 /Users/akash.b/week1/day4/project3/app.py
```
You should see:
```
* Running on http://0.0.0.0:5002
```

### 4. Run the test script
Open a new terminal:
```bash
python3 /Users/akash.b/week1/day4/project3/test_session.py
```

### 5. Test with curl

Start a session:
```bash
curl -s -X POST http://localhost:5002/start-session/caller_303
```

Get a session:
```bash
curl -s http://localhost:5002/get-session/caller_303
```

Update a session step:
```bash
curl -s -X PUT http://localhost:5002/update-session/caller_303/ivr_menu
```

Get session again (verify step changed):
```bash
curl -s http://localhost:5002/get-session/caller_303
```

### 6. Verify in Redis CLI

See all session keys:
```bash
redis-cli KEYS 'session:*'
```

See session data:
```bash
redis-cli GET session:caller_303
```

Check time remaining before expiry:
```bash
redis-cli TTL session:caller_303
```

## Verification Checklist
- [ ] Redis running (`redis-cli ping` returns PONG)
- [ ] Flask server running on port 5002
- [ ] `POST /start-session/<caller_id>` creates session with status 201
- [ ] `GET /get-session/<caller_id>` returns session data + TTL
- [ ] `PUT /update-session/<caller_id>/<step>` updates the step
- [ ] Session visible in `redis-cli`
- [ ] TTL is ~1800 seconds (30 minutes) and counts down
- [ ] Session auto-deletes after TTL expires

## Ports Used
- Flask: `5002`
- Redis: `6379`

## API Routes
| Route | Method | Description |
|---|---|---|
| `/start-session/<caller_id>` | POST | Creates a new session with 30-min TTL |
| `/get-session/<caller_id>` | GET | Returns session data and remaining TTL |
| `/update-session/<caller_id>/<step>` | PUT | Updates the session step value |

## Session Data Structure (stored in Redis)
```json
{
    "caller_id": "caller_303",
    "step": "greeting",
    "started_at": "2026-02-10T07:44:46.118866"
}
```

## Notes
- Sessions are stored with key format `session:<caller_id>`
- TTL is set to 1800 seconds (30 minutes)
- When updating a session, the remaining TTL is preserved
- Expired sessions return 404 on GET
