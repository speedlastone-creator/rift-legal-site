
import sqlite3
import json
import os

DATABASE = os.path.join(os.path.dirname(__file__), "rift.db")

def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection

def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS server_settings (
                server_id TEXT PRIMARY KEY,
                settings TEXT NOT NULL
            )
        """)

def get_server_settings(server_id):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT settings FROM server_settings WHERE server_id = ?",
            (server_id,)
        ).fetchone()

    if row:
        return json.loads(row["settings"])

    return {
        "welcome_messages": False,
        "leave_messages": False,
        "anti_spam": False,
        "anti_raid": False,
        "tickets": False
    }

def save_server_settings(server_id, settings):
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO server_settings (server_id, settings)
            VALUES (?, ?)
            ON CONFLICT(server_id)
            DO UPDATE SET settings = excluded.settings
        """, (server_id, json.dumps(settings)))
