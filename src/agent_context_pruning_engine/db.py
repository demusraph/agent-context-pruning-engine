import sqlite3
import json
from typing import List
from .models import ContextFrame

class SQLiteRepository:
    def __init__(self, db_path: str = "context_sieve.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS frames (
                    frame_id TEXT PRIMARY KEY,
                    session_id TEXT,
                    content TEXT,
                    embedding TEXT,
                    timestamp DATETIME
                )
            """)

    def save_frame(self, frame: ContextFrame):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO frames VALUES (?, ?, ?, ?, ?)",
                (str(frame.frame_id), frame.session_id, frame.content, 
                 json.dumps(frame.embedding), frame.timestamp.isoformat())
            )