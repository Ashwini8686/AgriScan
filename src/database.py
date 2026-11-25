import sqlite3
from pathlib import Path
from datetime import datetime
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = ROOT_DIR / "app" / "data" / "agriscan_history.db"

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH, timeout=30)
    connection.row_factory = sqlite3.Row
    return connection

def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS prediction_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                prediction TEXT NOT NULL,
                healthy_probability REAL NOT NULL,
                scab_probability REAL NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        columns = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(prediction_history)")
        }
        if "image_data" not in columns:
            connection.execute("ALTER TABLE prediction_history ADD COLUMN image_data BLOB")
        if "image_mime" not in columns:
            connection.execute("ALTER TABLE prediction_history ADD COLUMN image_mime TEXT")
        connection.commit()

def save_prediction(filename, prediction, healthy_probability,
                    scab_probability, image_data=None, image_mime=None):
    initialize_database()
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_connection() as connection:
        cursor = connection.execute("""
            INSERT INTO prediction_history (
                filename, prediction, healthy_probability,
                scab_probability, created_at, image_data, image_mime
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            str(filename), str(prediction), float(healthy_probability),
            float(scab_probability), created_at,
            sqlite3.Binary(image_data) if image_data else None,
            str(image_mime) if image_mime else None
        ))
        connection.commit()
        return {"id": cursor.lastrowid, "created_at": created_at}

def get_prediction_history(limit=500):
    initialize_database()
    limit = max(1, min(int(limit), 5000))
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT id, filename, prediction, healthy_probability,
                   scab_probability, created_at
            FROM prediction_history
            ORDER BY id DESC LIMIT ?
        """, (limit,)).fetchall()
    return pd.DataFrame([dict(row) for row in rows])

def get_prediction_image(record_id):
    initialize_database()
    with get_connection() as connection:
        row = connection.execute("""
            SELECT image_data, image_mime
            FROM prediction_history WHERE id = ?
        """, (int(record_id),)).fetchone()
    if not row or not row["image_data"]:
        return None
    return bytes(row["image_data"]), row["image_mime"] or "image/jpeg"

def clear_prediction_history():
    initialize_database()
    with get_connection() as connection:
        connection.execute("DELETE FROM prediction_history")
        connection.commit()

def delete_prediction(record_id):
    initialize_database()
    with get_connection() as connection:
        connection.execute(
            "DELETE FROM prediction_history WHERE id = ?", (int(record_id),)
        )
        connection.commit()
