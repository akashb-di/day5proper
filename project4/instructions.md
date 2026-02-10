# Project 4: Plivo Voice IVR with Full Stack

## Overview
A complete IVR (Interactive Voice Response) system using Flask + Plivo SDK + Redis + PostgreSQL. Callers hear a menu, press digits, and get routed — all logged in Redis (live sessions) and PostgreSQL (permanent history).

## Files
- `app.py` — Full IVR Flask server with answer, input handling, and call history
- `test_ivr.py` — Simulates 4 call flows locally (digits 1, 2, 3, 9)
- `test_from_db.py` — Pulls data from Project 2's database and runs it through the IVR
- `requirements.txt` — Python dependencies

## Prerequisites
- PostgreSQL running
- Redis running
- Plivo account (for live calls — optional for local testing)
- ngrok (for live calls — optional for local testing)

## Setup

### 1. Start PostgreSQL and Redis
```bash
brew services start postgresql@15
brew services start redis
```

### 2. Create the database
```bash
export PATH="/opt/homebrew/opt/postgresql@15/bin:$PATH"
createdb day4_ivr
```

### 3. Install dependencies
```bash
pip3 install -r /Users/akash.b/week1/day4/project4/requirements.txt
```

### 4. Start the Flask server
```bash
python3 /Users/akash.b/week1/day4/project4/app.py
```
This automatically creates the `call_logs` table. You should see:
```
* Running on http://0.0.0.0:5003
```

## Local Testing (No Plivo Needed)

### Run the full test simulation
```bash
python3 /Users/akash.b/week1/day4/project4/test_ivr.py
```
This simulates 4 calls: press 1 (sales), press 2 (support), press 3 (caller ID), press 9 (invalid).

### Run test using Project 2's database
```bash
python3 /Users/akash.b/week1/day4/project4/test_from_db.py
```
This pulls call logs from Project 2's `day4_calllog` DB and feeds them through the IVR.

### Test with curl

**Start a call (get greeting XML):**
```bash
curl -s -X POST http://localhost:5003/answer -d "From=+1234567890&To=+0987654321&CallUUID=test123"
```

**Press 1 — Sales:**
```bash
curl -s -X POST http://localhost:5003/handle-input -d "Digits=1&CallUUID=test123&From=+1234567890"
```

**Press 2 — Support:**
```bash
curl -s -X POST http://localhost:5003/handle-input -d "Digits=2&CallUUID=test123&From=+1234567890"
```

**Press 3 — Caller ID:**
```bash
curl -s -X POST http://localhost:5003/handle-input -d "Digits=3&CallUUID=test123&From=+1234567890"
```

**Press 9 — Invalid (redirects back to menu):**
```bash
curl -s -X POST http://localhost:5003/handle-input -d "Digits=9&CallUUID=test123&From=+1234567890"
```

**Get call history:**
```bash
curl -s http://localhost:5003/call-history/+1234567890
```

### Verify in Redis
```bash
redis-cli KEYS 'call:*'
redis-cli GET call:test123
redis-cli TTL call:test123
```

### Verify in DBeaver
Connect to `day4_ivr` database:

| Field | Value |
|---|---|
| Host | `localhost` |
| Port | `5432` |
| Database | `day4_ivr` |
| Username | `akash.b` |
| Password | *(leave empty)* |

Navigate to: **Schemas → public → Tables → call_logs**

## Live Testing with Plivo (3 Steps)

### Step 1: Update Plivo credentials in `app.py`
Replace the placeholder values:
```python
PLIVO_AUTH_ID = "your_real_auth_id"
PLIVO_AUTH_TOKEN = "your_real_auth_token"
```

### Step 2: Start ngrok
```bash
ngrok http 5003
```
Copy the URL (e.g. `https://xyz.ngrok-free.dev`)

### Step 3: Configure Plivo Console
1. Go to **Plivo Console** → **Phone Numbers** → click your number
2. Set **Answer URL** → `https://xyz.ngrok-free.dev/answer`
3. Set method → **POST**
4. Click **Save**

Now call your Plivo number from your phone and test all menu options.

## How the IVR Routing Works

```
Caller dials Plivo number
        │
        ▼
Plivo POSTs to /answer
        │
        ├──▶ Redis: store session {caller, step: "main_menu"}
        ├──▶ PostgreSQL: insert call log {status: "in_progress"}
        └──▶ Return XML: Speak greeting + listen for digit

Caller presses a digit
        │
        ▼
Plivo POSTs to /handle-input
        │
        ├──▶ Redis: update session step
        ├──▶ PostgreSQL: update call status
        └──▶ Return XML based on digit:
             1 → "Connecting to sales"      → DB: routed_sales
             2 → "Connecting to support"    → DB: routed_support
             3 → "Your caller ID is..."     → DB: caller_id_read
             other → "Invalid" + redirect   → DB: invalid_input
```

## Verification Checklist
- [ ] PostgreSQL running, `day4_ivr` database exists
- [ ] Redis running (`redis-cli ping` returns PONG)
- [ ] Flask server running on port 5003
- [ ] `/answer` returns IVR greeting XML
- [ ] Digit 1 → "Connecting to sales" XML + DB status `routed_sales`
- [ ] Digit 2 → "Connecting to support" XML + DB status `routed_support`
- [ ] Digit 3 → Reads back caller ID + DB status `caller_id_read`
- [ ] Digit 9 → "Invalid option" + redirects to `/answer`
- [ ] Sessions visible in Redis (`redis-cli KEYS 'call:*'`)
- [ ] Call logs visible in DBeaver (`day4_ivr` → `call_logs` table)
- [ ] `/call-history/<phone>` returns call history as JSON
- [ ] Redis sessions have TTL (~1800s) and auto-expire

## Ports Used
- Flask: `5003`
- PostgreSQL: `5432`
- Redis: `6379`
- ngrok: tunnels to `5003` (for live Plivo calls)

## Database Schema (day4_ivr → call_logs)
| Column | Type | Description |
|---|---|---|
| id | Integer (PK) | Auto-increment ID |
| caller_number | String(20) | Caller's phone number |
| called_number | String(20) | Called phone number |
| call_uuid | String(100) | Unique call identifier from Plivo |
| call_status | String(30) | Status: in_progress, routed_sales, routed_support, caller_id_read, invalid_input |
| created_at | DateTime | Timestamp of call |

## Notes
- The app handles Redis being down gracefully (logs error, continues without session)
- Sessions expire after 30 minutes automatically
- The `/answer` XML uses Plivo's `<GetDigits>` to capture keypress
- Invalid input uses `<Redirect>` to replay the menu
- Call history is filtered by caller phone number
