import os
import uuid
from pathlib import Path

from dotenv import load_dotenv
from supabase import create_client

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

SUPABASE_URL = os.environ["SUPABASE_URL"].strip()
SUPABASE_SECRET_KEY = os.environ["SUPABASE_SECRET_KEY"].strip()
SUPABASE_BUCKET = os.getenv("SUPABASE_BUCKET", "agriscan-images").strip()

supabase = create_client(SUPABASE_URL, SUPABASE_SECRET_KEY)
storage = supabase.storage.from_(SUPABASE_BUCKET)

MIME_EXTENSIONS = {
    "image/jpeg": "jpg",
    "image/png": "png",
    "image/webp": "webp",
}


def initialize_database():
    """Verify that the Supabase prediction table is accessible."""
    supabase.table("prediction_history").select("id").limit(1).execute()


def save_prediction(
    filename,
    prediction,
    healthy_probability,
    scab_probability,
    image_data=None,
    image_mime=None,
):
    image_path = None

    if image_data:
        if image_mime not in MIME_EXTENSIONS:
            raise ValueError("Unsupported image MIME type.")

        image_path = (
            f"uploads/{uuid.uuid4().hex}.{MIME_EXTENSIONS[image_mime]}"
        )

        storage.upload(
            image_path,
            bytes(image_data),
            {
                "content-type": image_mime,
                "upsert": "false",
            },
        )

    payload = {
        "filename": str(filename),
        "prediction": str(prediction),
        "healthy_probability": float(healthy_probability) / 100.0,
        "scab_probability": float(scab_probability) / 100.0,
        "image_path": image_path,
        "image_mime": image_mime if image_path else None,
    }

    try:
        response = (
            supabase.table("prediction_history")
            .insert(payload)
            .execute()
        )
    except Exception:
        if image_path:
            try:
                storage.remove([image_path])
            except Exception:
                pass
        raise

    record = response.data[0]

    return {
        "id": record["id"],
        "created_at": record["created_at"],
    }


def get_prediction_history(limit=500):
    limit = max(1, min(int(limit), 5000))

    response = (
        supabase.table("prediction_history")
        .select(
            "id,filename,prediction,healthy_probability,"
            "scab_probability,created_at"
        )
        .order("created_at", desc=True)
        .order("id", desc=True)
        .limit(limit)
        .execute()
    )

    records = response.data or []

    for record in records:
        record["healthy_probability"] = (
            float(record["healthy_probability"]) * 100.0
        )
        record["scab_probability"] = (
            float(record["scab_probability"]) * 100.0
        )

    return records


def get_prediction_image(record_id):
    response = (
        supabase.table("prediction_history")
        .select("image_path,image_mime")
        .eq("id", int(record_id))
        .limit(1)
        .execute()
    )

    if not response.data:
        return None

    record = response.data[0]
    image_path = record.get("image_path")

    if not image_path:
        return None

    image_data = storage.download(image_path)

    return bytes(image_data), record.get("image_mime") or "image/jpeg"


def delete_prediction(record_id):
    record = (
        supabase.table("prediction_history")
        .select("image_path")
        .eq("id", int(record_id))
        .limit(1)
        .execute()
    )

    if not record.data:
        return

    image_path = record.data[0].get("image_path")

    if image_path:
        storage.remove([image_path])

    supabase.table("prediction_history").delete().eq(
        "id", int(record_id)
    ).execute()


def clear_prediction_history():
    response = (
        supabase.table("prediction_history")
        .select("id,image_path")
        .limit(5000)
        .execute()
    )

    records = response.data or []

    paths = [
        record["image_path"]
        for record in records
        if record.get("image_path")
    ]

    for start in range(0, len(paths), 100):
        storage.remove(paths[start:start + 100])

    for start in range(0, len(records), 100):
        ids = [record["id"] for record in records[start:start + 100]]
        supabase.table("prediction_history").delete().in_(
            "id", ids
        ).execute()
