
from flask import Flask, jsonify, request
from .database import (
    initialize_database,
    get_server_settings,
    save_server_settings
)
import os
import hmac

app = Flask(__name__)

initialize_database()

@app.route("/")
def home():
    return jsonify({
        "name": "RIFT API",
        "status": "online",
        "version": "1.1.0"
    })

@app.route("/api/status")
def status():
    return jsonify({
        "bot": "RIFT",
        "status": "waiting_for_bot_connection"
    })

def authorized():
    expected = os.environ.get("RIFT_API_KEY", "")
    provided = request.headers.get("X-API-Key", "")
    return bool(expected) and hmac.compare_digest(expected, provided)

@app.route("/api/settings/<server_id>", methods=["GET"])
def get_settings(server_id):
    if not authorized():
        return jsonify({"error": "Unauthorized"}), 401

    return jsonify(get_server_settings(server_id))

@app.route("/api/settings/<server_id>", methods=["POST"])
def save_settings(server_id):
    if not authorized():
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid settings"}), 400

    allowed = {
        "welcome_messages",
        "leave_messages",
        "anti_spam",
        "anti_raid",
        "tickets"
    }

    if not all(
        key in allowed and isinstance(value, bool)
        for key, value in data.items()
    ):
        return jsonify({"error": "Invalid setting"}), 400

    settings = get_server_settings(server_id)
    settings.update(data)
    save_server_settings(server_id, settings)

    return jsonify({
        "success": True,
        "settings": settings
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
