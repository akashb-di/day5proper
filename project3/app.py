from flask import Flask, jsonify
import redis
import json
from datetime import datetime

app = Flask(__name__)

r = redis.Redis(host="localhost", port=6379, decode_responses=True)


@app.route("/start-session/<caller_id>", methods=["POST"])
def start_session(caller_id):
    key = f"session:{caller_id}"
    data = {"caller_id": caller_id, "step": "greeting", "started_at": datetime.utcnow().isoformat()}
    r.setex(key, 1800, json.dumps(data))  # 30-minute expiry
    return jsonify({"message": "Session started", "data": data}), 201


@app.route("/get-session/<caller_id>", methods=["GET"])
def get_session(caller_id):
    key = f"session:{caller_id}"
    data = r.get(key)
    if not data:
        return jsonify({"error": "Session not found or expired"}), 404
    ttl = r.ttl(key)
    return jsonify({"data": json.loads(data), "ttl_seconds": ttl})


@app.route("/update-session/<caller_id>/<step>", methods=["PUT"])
def update_session(caller_id, step):
    key = f"session:{caller_id}"
    data = r.get(key)
    if not data:
        return jsonify({"error": "Session not found or expired"}), 404
    ttl = r.ttl(key)
    session = json.loads(data)
    session["step"] = step
    r.setex(key, ttl, json.dumps(session))  # preserve remaining TTL
    return jsonify({"message": "Session updated", "data": session})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)
