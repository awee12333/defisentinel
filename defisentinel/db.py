import sqlite3
from pathlib import Path
from .config import DB_PATH

def get_db(path: str | None = None) -> sqlite3.Connection:
    p = path or DB_PATH
    conn = sqlite3.connect(p)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    _init_tables(conn)
    return conn

def _init_tables(conn: sqlite3.Connection):
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS token_usage (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        run_id TEXT NOT NULL,
        agent_name TEXT NOT NULL,
        prompt_tokens INTEGER DEFAULT 0,
        completion_tokens INTEGER DEFAULT 0,
        total_tokens INTEGER DEFAULT 0,
        model TEXT DEFAULT '',
        timestamp TEXT DEFAULT (datetime('now'))
    );
    CREATE TABLE IF NOT EXISTS risk_assessments (
        run_id TEXT PRIMARY KEY,
        protocol TEXT NOT NULL,
        overall_score REAL DEFAULT 0,
        risk_level TEXT DEFAULT 'safe',
        factors_json TEXT DEFAULT '[]',
        summary TEXT DEFAULT '',
        timestamp TEXT DEFAULT (datetime('now'))
    );
    CREATE TABLE IF NOT EXISTS alerts (
        id TEXT PRIMARY KEY,
        protocol TEXT NOT NULL,
        risk_level TEXT NOT NULL,
        title TEXT NOT NULL,
        description TEXT DEFAULT '',
        timestamp TEXT DEFAULT (datetime('now'))
    );
    CREATE INDEX IF NOT EXISTS idx_usage_run ON token_usage(run_id);
    CREATE INDEX IF NOT EXISTS idx_alerts_protocol ON alerts(protocol);
    """)
    conn.commit()
