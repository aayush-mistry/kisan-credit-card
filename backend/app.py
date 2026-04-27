from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import joblib
import pandas as pd
import numpy as np
import os
import json

# Import database functions
from backend.database import init_db, insert_prediction, fetch_all_records, update_status, fetch_metrics

app = FastAPI(title="Kisan Credit Risk API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
init_db()

# ✅ FIXED PATHS (important for Render)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_DIR = os.path.join(BASE_DIR, "model")
MODEL_PATH = os.path.join(MODEL_DIR, "model.joblib")
LE_PATH = os.path.join(MODEL_DIR, "label_encoder.joblib")

# Load model safely
model = None
label_encoder = None

try:
    if os.path.exists(MODEL_PATH) and os.path.exists(LE_PATH):
        model = joblib.load(MODEL_PATH)
        label_encoder = joblib.load(LE_PATH)
        print("✅ Model and Label Encoder loaded successfully")
    else:
        print("⚠️ Model files not found. Check model directory.")
except Exception as e:
    print(f"❌ Error loading model: {e}")

# Request schema
class PredictionRequest(BaseModel):
    crop_type: str
    rainfall: int
    land_size: float
    loan_amount: int
    market_trend: int

# Prediction API
@app.post("/api/predict")
async def predict_risk(req: PredictionRequest):
    if model is None or label_encoder is None:
        raise HTTPException(status_code=500, detail="Model not loaded properly.")

    try:
        # Encode crop
        crop_encoded = label_encoder.transform([req.crop_type])[0]

        # Prepare features
        features = np.array([[crop_encoded, req.rainfall, req.land_size, req.loan_amount, req.market_trend]])

        # Predict
        prediction = model.predict(features)[0]

        # Explainability
        key_factors = []
        loan_per_acre = req.loan_amount / req.land_size

        if loan_per_acre > 100000:
            key_factors.append("High loan per land size increases risk.")
        else:
            key_factors.append("Loan is manageable for land size.")

        if req.rainfall < 400:
            key_factors.append("Low rainfall (drought risk).")
        elif req.rainfall > 1200:
            key_factors.append("Excess rainfall (flood risk).")
        else:
            key_factors.append("Normal rainfall conditions.")

        if req.market_trend <= 4:
            key_factors.append("Poor market conditions.")
        elif req.market_trend >= 8:
            key_factors.append("Strong market conditions.")

        factors_str = json.dumps(key_factors)

        # Save to DB
        insert_prediction(
            req.crop_type,
            req.rainfall,
            req.land_size,
            req.loan_amount,
            req.market_trend,
            str(prediction),
            factors_str
        )

        return {
            "prediction": str(prediction),
            "key_factors": key_factors
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# Get all records
@app.get("/api/records")
async def get_records():
    records = fetch_all_records()
    for r in records:
        try:
            r["key_factors"] = json.loads(r["key_factors"])
        except:
            r["key_factors"] = []
    return records


# Update status
class StatusUpdateRequest(BaseModel):
    status: str

@app.put("/api/records/{record_id}/status")
async def update_record_status(record_id: int, req: StatusUpdateRequest):
    valid_statuses = ["Pending", "Approved", "Rejected", "Hold"]

    if req.status not in valid_statuses:
        raise HTTPException(status_code=400, detail="Invalid status")

    success = update_status(record_id, req.status)

    if not success:
        raise HTTPException(status_code=404, detail="Record not found")

    return {"message": "Status updated successfully"}


# Metrics API
@app.get("/api/metrics")
async def get_metrics():
    return fetch_metrics()


# ✅ FIXED FRONTEND PATH
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

if os.path.exists(FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
else:
    print("⚠️ Frontend folder not found. Skipping static mount.")


# Local run (not used in Render)
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8080, reload=True)