"""SQLite-backed chat memory for Jacky."""
import sqlite3

DB_PATH = "jacky.db"


def _connect(db_path=DB_PATH):
    return sqlite3.connect(db_path)


def init_db(db_path=DB_PATH):
    """Create the chat table if it does not exist yet."""
    with _connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def save_message(role, content, db_path=DB_PATH):
    """Store one message. role is 'user' or 'assistant'."""
    with _connect(db_path) as conn:
        conn.execute(
            "INSERT INTO chat_history (role, content) VALUES (?, ?)",
            (role, content),
        )


def get_recent_messages(limit=6, db_path=DB_PATH):
    """Return the last `limit` messages, oldest first, in Ollama chat format."""
    with _connect(db_path) as conn:
        rows = conn.execute(
            "SELECT role, content FROM chat_history ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    rows.reverse()
    return [{"role": role, "content": content} for role, content in rows]


def clear_history(db_path=DB_PATH):
    """Delete all stored messages."""
    with _connect(db_path) as conn:
        conn.execute("DELETE FROM chat_history")
