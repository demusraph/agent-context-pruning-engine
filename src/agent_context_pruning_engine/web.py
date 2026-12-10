import sqlite3
import time
from typing import List, Dict, Any
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="ContextSieve Engine")

class PruningMetrics(BaseModel):
    tokens_saved: int
    latency_ms: float
    retention_ratio: float
    timestamp: float

class Database:
    def __init__(self, db_path: str = "context_sieve.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tokens_saved INTEGER,
                    latency_ms REAL,
                    retention_ratio REAL,
                    timestamp REAL
                )
            """)

    def record_metric(self, m: PruningMetrics):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO metrics (tokens_saved, latency_ms, retention_ratio, timestamp) VALUES (?, ?, ?, ?)",
                (m.tokens_saved, m.latency_ms, m.retention_ratio, m.timestamp)
            )

    def get_latest(self, limit: int = 50) -> List[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM metrics ORDER BY timestamp DESC LIMIT ?", (limit,))
            return [dict(row) for row in cursor.fetchall()]

db = Database()

@app.post("/api/ingest")
async def ingest(metrics: PruningMetrics):
    db.record_metric(metrics)
    return {"status": "success"}

@app.get("/api/metrics")
async def get_metrics():
    return db.get_latest()