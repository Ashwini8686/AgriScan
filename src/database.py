
from pathlib import Path
import sqlite3

import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[1]
DATABASE_DIR = ROOT_DIR / "app" / "data"
DATABASE_PATH = DATABASE_DIR / "agriscan_history.db"


def get_connection():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                prediction TEXT NOT NULL,
                healthy_probability REAL NOT NULL,
                scab_probability REAL NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_prediction(
    filename,
    prediction,
    healthy_probability,
    scab_probability
):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO predictions (
                filename,
                prediction,
                healthy_probability,
                scab_probability
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                filename,
                prediction,
                float(healthy_probability),
                float(scab_probability)
            )
        )


def get_prediction_history(limit=500):
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                id,
                filename,
                prediction,
                healthy_probability,
                scab_probability,
                created_at
            FROM predictions
            ORDER BY id DESC
            LIMIT ?
            """,
            (int(limit),)
        ).fetchall()

    return pd.DataFrame([dict(row) for row in rows])


def clear_prediction_history():
    with get_connection() as connection:
        connection.execute("DELETE FROM predictions")
