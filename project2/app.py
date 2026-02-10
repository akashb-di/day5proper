from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "postgresql://akash.b@localhost:5432/day4_calllog"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class CallLog(db.Model):
    __tablename__ = "call_logs"

    id = db.Column(db.Integer, primary_key=True)
    caller_number = db.Column(db.String(20), nullable=False)
    called_number = db.Column(db.String(20), nullable=False)
    call_status = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


@app.route("/log-call", methods=["POST"])
def log_call():
    data = request.get_json()
    entry = CallLog(
        caller_number=data["caller_number"],
        called_number=data["called_number"],
        call_status=data["call_status"],
    )
    db.session.add(entry)
    db.session.commit()
    return jsonify({"message": "Call logged", "id": entry.id}), 201


@app.route("/call-logs", methods=["GET"])
def get_call_logs():
    logs = CallLog.query.all()
    result = [
        {
            "id": log.id,
            "caller_number": log.caller_number,
            "called_number": log.called_number,
            "call_status": log.call_status,
            "created_at": log.created_at.isoformat(),
        }
        for log in logs
    ]
    return jsonify(result)


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=5001, debug=True)
