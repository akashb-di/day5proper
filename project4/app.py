from flask import Flask, request, jsonify, Response
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import redis
import json
import plivo

app = Flask(__name__)

# PostgreSQL
app.config["SQLALCHEMY_DATABASE_URI"] = "postgresql://akash.b@localhost:5432/day4_ivr"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# Redis
r = redis.Redis(host="localhost", port=6379, decode_responses=True)

# Plivo credentials (replace with real ones later)
PLIVO_AUTH_ID = "YOUR_PLIVO_AUTH_ID"
PLIVO_AUTH_TOKEN = "YOUR_PLIVO_AUTH_TOKEN"


class CallLog(db.Model):
    __tablename__ = "call_logs"

    id = db.Column(db.Integer, primary_key=True)
    caller_number = db.Column(db.String(20), nullable=False)
    called_number = db.Column(db.String(20), nullable=False)
    call_uuid = db.Column(db.String(100), nullable=True)
    call_status = db.Column(db.String(30), default="in_progress")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


def xml_response(xml_string):
    return Response(xml_string, content_type="application/xml")


@app.route("/answer", methods=["GET", "POST"])
def answer():
    caller = request.values.get("From", "unknown")
    called = request.values.get("To", "unknown")
    call_uuid = request.values.get("CallUUID", "unknown")

    # Store session in Redis with 30-min expiry
    session_data = {
        "caller_number": caller,
        "called_number": called,
        "call_uuid": call_uuid,
        "step": "main_menu",
        "started_at": datetime.utcnow().isoformat(),
    }
    try:
        r.setex(f"call:{call_uuid}", 1800, json.dumps(session_data))
    except redis.ConnectionError:
        app.logger.error("Redis is down — proceeding without session")

    # Log call start in PostgreSQL
    entry = CallLog(
        caller_number=caller,
        called_number=called,
        call_uuid=call_uuid,
        call_status="in_progress",
    )
    db.session.add(entry)
    db.session.commit()

    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <GetDigits action="/handle-input" method="POST" timeout="10" numDigits="1" retries="1">
        <Speak>Welcome to Acme Corp. Press 1 for Sales, Press 2 for Support, Press 3 to hear your caller ID.</Speak>
    </GetDigits>
    <Speak>No input received. Goodbye.</Speak>
</Response>"""
    return xml_response(xml)


@app.route("/handle-input", methods=["GET", "POST"])
def handle_input():
    digit = request.values.get("Digits", "")
    call_uuid = request.values.get("CallUUID", "unknown")
    caller = request.values.get("From", "unknown")

    # Read session from Redis
    try:
        session_data = r.get(f"call:{call_uuid}")
        if session_data:
            session = json.loads(session_data)
            session["step"] = f"pressed_{digit}"
            r.setex(f"call:{call_uuid}", 1800, json.dumps(session))
    except redis.ConnectionError:
        app.logger.error("Redis is down — proceeding without session")

    if digit == "1":
        # Route to sales
        _update_call_status(call_uuid, "routed_sales")
        xml = """<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Speak>Connecting to sales. Goodbye.</Speak>
</Response>"""

    elif digit == "2":
        # Route to support
        _update_call_status(call_uuid, "routed_support")
        xml = """<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Speak>Connecting to support. Goodbye.</Speak>
</Response>"""

    elif digit == "3":
        # Read back caller ID
        _update_call_status(call_uuid, "caller_id_read")
        spoken_number = " ".join(list(caller.lstrip("+")))
        xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Speak>Your caller ID is {spoken_number}. Goodbye.</Speak>
</Response>"""

    else:
        # Invalid input — redirect back to /answer
        _update_call_status(call_uuid, "invalid_input")
        xml = """<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Speak>Invalid option.</Speak>
    <Redirect method="POST">/answer</Redirect>
</Response>"""

    return xml_response(xml)


@app.route("/call-history/<phone_number>", methods=["GET"])
def call_history(phone_number):
    logs = CallLog.query.filter_by(caller_number=phone_number).order_by(CallLog.created_at.desc()).all()
    result = [
        {
            "id": log.id,
            "caller_number": log.caller_number,
            "called_number": log.called_number,
            "call_uuid": log.call_uuid,
            "call_status": log.call_status,
            "created_at": log.created_at.isoformat(),
        }
        for log in logs
    ]
    return jsonify(result)


def _update_call_status(call_uuid, status):
    log = CallLog.query.filter_by(call_uuid=call_uuid).first()
    if log:
        log.call_status = status
        db.session.commit()


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=5003, debug=True)
