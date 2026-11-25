from datetime import datetime
import os
from io import BytesIO
from functools import lru_cache
import pandas as pd
from PIL import Image
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from src.prediction import load_model, predict_image
from src.database import (
    initialize_database, save_prediction, get_prediction_history,
    get_prediction_image
)

app = FastAPI(title="AgriScan API", version="1.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in os.getenv(
            "AGRISCAN_ALLOWED_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")
        if origin.strip()
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

initialize_database()

@lru_cache(maxsize=1)
def get_model():
    return load_model()

@app.get("/api/health")
def health():
    try:
        model = get_model()
        return {
            "status": "online",
            "model": type(model).__name__,
            "features": int(model.n_features_in_),
            "classes": ["Healthy", "Apple Scab"],
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.post("/api/predict")
async def predict(file: UploadFile = File(...)):
    allowed = {"image/jpeg", "image/png", "image/webp"}
    if file.content_type not in allowed:
        raise HTTPException(status_code=400, detail="Upload a JPG, PNG or WEBP image.")

    try:
        contents = await file.read()
        if not contents:
            raise HTTPException(status_code=400, detail="Empty image.")

        image = Image.open(BytesIO(contents)).convert("RGB")
        result = predict_image(image, get_model())

        prediction = str(result["prediction"])
        healthy = float(result["healthy_probability"])
        scab = float(result["scab_probability"])

        saved_record = save_prediction(
            file.filename or "uploaded_leaf",
            prediction,
            healthy,
            scab,
            image_data=contents,
            image_mime=file.content_type
        )

        features = result.get("features", {})
        if hasattr(features, "to_dict"):
            features = features.to_dict()
        elif hasattr(features, "tolist"):
            features = features.tolist()

        if isinstance(features, dict):
            features = {str(k): float(v) for k, v in features.items()}

        return {
            "filename": file.filename,
            "prediction": prediction,
            "predicted_label": str(result.get("predicted_label", prediction)),
            "healthy_probability": healthy,
            "scab_probability": scab,
            "id": saved_record["id"],
            "created_at": saved_record["created_at"],
            "features": features,
        }
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.get("/api/images/{record_id}")
def prediction_image(record_id: int):
    image = get_prediction_image(record_id)
    if image is None:
        raise HTTPException(status_code=404, detail="No saved image for this older record.")
    data, mime = image
    return Response(
        content=data,
        media_type=mime,
        headers={"Cache-Control": "public, max-age=3600"}
    )

@app.get("/api/history")
def history():
    try:
        records = get_prediction_history(limit=500)
        if records is None or records.empty:
            return {"records": [], "total": 0}
        records = records.astype(object).where(pd.notna(records), None)
        return {"records": records.to_dict(orient="records"), "total": len(records)}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.get("/api/metrics")
def metrics():
    try:
        records = get_prediction_history(limit=500)
        if records is None or records.empty:
            return {"total_scans": 0, "healthy": 0, "apple_scab": 0, "scab_rate": 0}
        total = len(records)
        scab = int((records["prediction"] == "Apple Scab").sum())
        healthy = int((records["prediction"] == "Healthy").sum())
        return {
            "total_scans": total,
            "healthy": healthy,
            "apple_scab": scab,
            "scab_rate": round(scab / total * 100, 2) if total else 0,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
