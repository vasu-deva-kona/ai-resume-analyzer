"""SQLite storage for analysis history."""

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path

import pandas as pd

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "resume_analyzer.db"


@contextmanager
def _connect(db_path: Path = DB_PATH):
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(db_path: Path = DB_PATH) -> None:
    with _connect(db_path) as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                candidate_name TEXT,
                filename TEXT,
                job_title TEXT,
                overall_score REAL,
                text_similarity REAL,
                skill_match REAL,
                quality_score REAL,
                details_json TEXT
            )"""
        )


def save_analysis(result: dict, db_path: Path = DB_PATH) -> int:
    s = result["scores"]
    with _connect(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO analyses (created_at, candidate_name, filename, job_title, overall_score,"
            " text_similarity, skill_match, quality_score, details_json) VALUES (?,?,?,?,?,?,?,?,?)",
            (result["created_at"], result["info"]["name"], result["filename"], result["job_title"],
             s["overall"], s["text_similarity"], s["skill_match"], s["quality"], json.dumps(result)),
        )
        return cur.lastrowid


def get_history(db_path: Path = DB_PATH) -> pd.DataFrame:
    with _connect(db_path) as conn:
        return pd.read_sql_query(
            "SELECT id, created_at, candidate_name, filename, job_title, overall_score,"
            " text_similarity, skill_match, quality_score FROM analyses ORDER BY id DESC",
            conn,
        )


def load_analysis(analysis_id: int, db_path: Path = DB_PATH) -> dict | None:
    with _connect(db_path) as conn:
        row = conn.execute("SELECT details_json FROM analyses WHERE id = ?", (analysis_id,)).fetchone()
    return json.loads(row[0]) if row else None


def clear_history(db_path: Path = DB_PATH) -> None:
    with _connect(db_path) as conn:
        conn.execute("DELETE FROM analyses")
