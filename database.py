# ==================================================
# DATABASE - SHIELDX PROTECT
# ==================================================

import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "croxy.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS warnings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            guild_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            moderator_id INTEGER NOT NULL,
            reason TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()
    print(f"Database ready: {DB_PATH}")


def add_warning(guild_id, user_id, moderator_id, reason=""):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO warnings (guild_id, user_id, moderator_id, reason) VALUES (?, ?, ?, ?)",
        (guild_id, user_id, moderator_id, reason),
    )
    conn.commit()
    wid = cursor.lastrowid
    conn.close()
    return wid


def get_warnings(guild_id, user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM warnings WHERE guild_id = ? AND user_id = ? ORDER BY created_at DESC",
        (guild_id, user_id),
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def count_warnings(guild_id, user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COUNT(*) FROM warnings WHERE guild_id = ? AND user_id = ?",
        (guild_id, user_id),
    )
    total = cursor.fetchone()[0]
    conn.close()
    return total


def get_warning(guild_id, user_id, warning_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM warnings WHERE guild_id = ? AND user_id = ? AND id = ?",
        (guild_id, user_id, warning_id),
    )
    row = cursor.fetchone()
    conn.close()
    return row


def remove_warning(guild_id, user_id, warning_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM warnings WHERE guild_id = ? AND user_id = ? AND id = ?",
        (guild_id, user_id, warning_id),
    )
    conn.commit()
    removed = cursor.rowcount
    conn.close()
    return removed


def clear_warnings(guild_id, user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM warnings WHERE guild_id = ? AND user_id = ?",
        (guild_id, user_id),
    )
    conn.commit()
    n = cursor.rowcount
    conn.close()
    return n