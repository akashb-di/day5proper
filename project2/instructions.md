# Project 2: PostgreSQL + SQLAlchemy Integration

## Overview
A Flask app with SQLAlchemy connected to PostgreSQL. Provides API endpoints to log and retrieve call data. Viewable in DBeaver.

## Files
- `app.py` — Flask server with `/log-call` (POST) and `/call-logs` (GET)
- `test_log_call.py` — Script to insert 3 fake call log entries
- `requirements.txt` — Python dependencies

## Prerequisites
- PostgreSQL installed and running
- DBeaver installed for database viewing

## Setup

### 1. Start PostgreSQL (if not already running)
```bash
brew services start postgresql@15
```

### 2. Create the database
```bash
export PATH="/opt/homebrew/opt/postgresql@15/bin:$PATH"
createdb day4_calllog
```

### 3. Install dependencies
```bash
pip3 install -r /Users/akash.b/week1/day4/project2/requirements.txt
```

### 4. Start the Flask server
```bash
python3 /Users/akash.b/week1/day4/project2/app.py
```
This automatically creates the `call_logs` table. You should see:
```
* Running on http://0.0.0.0:5001
```

### 5. Insert test data
Open a new terminal:
```bash
python3 /Users/akash.b/week1/day4/project2/test_log_call.py
```

### 6. Test with curl

Insert a call log:
```bash
curl -s -X POST http://localhost:5001/log-call -H "Content-Type: application/json" -d '{"caller_number": "+1111111111", "called_number": "+2222222222", "call_status": "completed"}'
```

Get all call logs:
```bash
curl -s http://localhost:5001/call-logs
```

### 7. Verify in DBeaver
Connect to PostgreSQL with these settings:

| Field | Value |
|---|---|
| Host | `localhost` |
| Port | `5432` |
| Database | `day4_calllog` |
| Username | `akash.b` |
| Password | *(leave empty)* |

Navigate to: **Schemas → public → Tables → call_logs**

## Verification Checklist
- [ ] PostgreSQL running (`brew services list` shows postgresql@15 started)
- [ ] Database `day4_calllog` exists
- [ ] Flask server running on port 5001
- [ ] `POST /log-call` returns `{"message": "Call logged", "id": ...}` with status 201
- [ ] `GET /call-logs` returns all logs as JSON
- [ ] `call_logs` table visible in DBeaver with data

## Ports Used
- Flask: `5001`
- PostgreSQL: `5432`

## Database Schema
| Column | Type | Description |
|---|---|---|
| id | Integer (PK) | Auto-increment ID |
| caller_number | String(20) | Caller's phone number |
| called_number | String(20) | Called phone number |
| call_status | String(20) | Status: completed, missed, failed |
| created_at | DateTime | Timestamp of entry |
