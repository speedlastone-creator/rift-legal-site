
import os
import hmac
import secrets
import requests

from flask import Flask, jsonify, request, redirect, session
from urllib.parse import urlencode

from .database import (
    initialize_database,
    get_server_settings,
    save_server_settings
)

app = Flask(__name__)

app.secret_key = os.environ.get("SESSION_SECRET", "change-this-before-deployment")

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_SAMESITE="None"
)

DISCORD_CLIENT_ID = os.environ.get("DISCORD_CLIENT_ID", "")
DISCORD_CLIENT_SECRET = os.environ.get("DISCORD_CLIENT_SECRET", "")
DISCORD_REDIRECT_URI = os.environ.get("DISCORD_REDIRECT_URI", "")
OWNER_DISCORD_ID = os.environ.get("OWNER_DISCORD_ID", "")

DASHBOARD_URL = "https://speedlastone-creator.github.io/rift-legal-site/owner/"

initialize_database()


def owner_required():
    return (
        bool(OWNER_DISCORD_ID)
        and session.get("owner_id") == OWNER_DISCORD_ID
    )


@app.after_request
def add_cors_headers(response):
    origin = request.headers.get("Origin")

    if origin == "https://speedlastone-creator.github.io":
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        response.headers["Vary"] = "Origin"

    return response


@app.route("/")
def home():
    return jsonify({
        "name": "RIFT API",
        "status": "online",
        "version": "1.2.0"
    })


@app.route("/auth/discord")
def discord_login():
    if not all([
        DISCORD_CLIENT_ID,
        DISCORD_CLIENT_SECRET,
        DISCORD_REDIRECT_URI,
        OWNER_DISCORD_ID
    ]):
        return jsonify({"error": "Discord login is not configured"}), 503

    state = secrets.token_urlsafe(32)
    session["oauth_state"] = state

    params = {
        "client_id": DISCORD_CLIENT_ID,
        "redirect_uri": DISCORD_REDIRECT_URI,
        "response_type": "code",
        "scope": "identify",
        "state": state
    }

    return redirect(
        "https://discord.com/oauth2/authorize?" + urlencode(params)
    )


@app.route("/auth/callback")
def discord_callback():
    if request.args.get("state") != session.get("oauth_state"):
        return jsonify({"error": "Invalid login state"}), 403

    session.pop("oauth_state", None)

    code = request.args.get("code")

    if not code:
        return jsonify({"error": "Discord authorization failed"}), 400

    token_response = requests.post(
        "https://discord.com/api/oauth2/token",
        data={
            "client_id": DISCORD_CLIENT_ID,
            "client_secret": DISCORD_CLIENT_SECRET,
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": DISCORD_REDIRECT_URI
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=15
    )

    if not token_response.ok:
        return jsonify({"error": "Could not complete Discord login"}), 400

    access_token = token_response.json().get("access_token")

    user_response = requests.get(
        "https://discord.com/api/users/@me",
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=15
    )

    if not user_response.ok:
        return jsonify({"error": "Could not verify Discord account"}), 400

    user = user_response.json()

    if user.get("id") != OWNER_DISCORD_ID:
        return jsonify({"error": "You are not authorized to access RIFT Owner Dashboard"}), 403

    session.clear()
    session["owner_id"] = user["id"]

    return redirect(DASHBOARD_URL)


@app.route("/api/owner/me")
def owner_me():
    if not owner_required():
        return jsonify({"authenticated": False}), 401

    return jsonify({
        "authenticated": True,
        "owner_id": session["owner_id"]
    })


@app.route("/auth/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"success": True})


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
def save_settings_route(server_id):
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

