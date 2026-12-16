
from flask import Flask, jsonify, request

app = Flask(__name__)

# Temporary settings storage
server_settings = {}

@app.route("/")
def home():
    return jsonify({
        "name": "RIFT API",
        "status": "online",
        "version": "1.0.0"
    })

@app.route("/api/status")
def status():
    return jsonify({
        "bot": "RIFT",
        "status": "waiting_for_bot_connection"
    })

@app.route("/api/settings/<server_id>", methods=["GET"])
def get_settings(server_id):
    settings = server_settings.get(server_id, {
        "welcome_messages": False,
        "leave_messages": False,
        "anti_spam": False,
        "anti_raid": False,
        "tickets": False
    })

    return jsonify(settings)

@app.route("/api/settings/<server_id>", methods=["POST"])
def save_settings(server_id):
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

    if not all(key in allowed and isinstance(value, bool)
               for key, value in data.items()):
        return jsonify({"error": "Invalid setting"}), 400

    server_settings[server_id] = {
        **server_settings.get(server_id, {}),
        **data
    }

    return jsonify({
        "success": True,
        "settings": server_settings[server_id]
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
