"""
session_manager.py — Persistent SQLite storage for chat history.

Provides persistent conversation memory across server restarts.
Replaces the in-memory dictionary previously used in chat.py.
"""

import json
import logging
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

from langchain_core.messages import AIMessage, HumanMessage

logger = logging.getLogger(__name__)

# Ensure data directory exists
DB_DIR = Path(__file__).resolve().parents[2] / "data"
DB_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DB_DIR / "chat_sessions.db"

def _get_connection():
    """Get a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the SQLite schema."""
    with _get_connection() as conn:
        cursor = conn.cursor()
        
        # Table for storing individual messages
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Index for faster retrieval by session
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_session_id 
            ON messages (session_id)
        ''')
        
        conn.commit()
    logger.info("Session database initialized at %s", DB_PATH)

# Initialize on import
init_db()


def add_message(session_id: str, role: str, content: str):
    """
    Add a single message to a session.
    Role must be 'user' or 'assistant'.
    """
    if role not in ('user', 'assistant'):
        raise ValueError("Role must be 'user' or 'assistant'")
        
    with _get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
            (session_id, role, content)
        )
        conn.commit()

def get_session_history(session_id: str) -> List[Any]:
    """
    Retrieve history for a session as LangChain message objects.
    """
    with _get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT role, content FROM messages WHERE session_id = ? ORDER BY timestamp ASC",
            (session_id,)
        )
        rows = cursor.fetchall()
        
    history = []
    for row in rows:
        role = row['role']
        content = row['content']
        if role == 'user':
            history.append(HumanMessage(content=content))
        elif role == 'assistant':
            history.append(AIMessage(content=content))
            
    return history

def get_session_history_raw(session_id: str) -> List[Dict[str, str]]:
    """
    Retrieve history for a session as raw dictionaries (for API responses).
    """
    with _get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT role, content, timestamp FROM messages WHERE session_id = ? ORDER BY timestamp ASC",
            (session_id,)
        )
        rows = cursor.fetchall()
        
    return [
        {
            "role": row["role"],
            "content": row["content"],
            "timestamp": row["timestamp"]
        }
        for row in rows
    ]

def list_sessions() -> List[Dict[str, Any]]:
    """
    Get a list of all unique sessions with their most recent message preview.
    """
    with _get_connection() as conn:
        cursor = conn.cursor()
        # Get the latest message for each session to act as a preview/title
        cursor.execute('''
            SELECT session_id, content, MAX(timestamp) as last_updated
            FROM messages 
            WHERE role = 'user'
            GROUP BY session_id
            ORDER BY last_updated DESC
        ''')
        rows = cursor.fetchall()
        
    return [
        {
            "session_id": row["session_id"],
            "preview": row["content"][:50] + "..." if len(row["content"]) > 50 else row["content"],
            "last_updated": row["last_updated"]
        }
        for row in rows
    ]

def clear_session(session_id: str):
    """
    Delete all messages for a given session.
    """
    with _get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
        conn.commit()
    logger.info("Cleared session: %s", session_id)
