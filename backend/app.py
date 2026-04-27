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
from database import init_db, insert_prediction, fetch_all_records, update_status, fetch_metrics

app = FastAPI(title="Kisan Credit Risk API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
init_db()

# Ensure models are loaded
MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'model')
MODEL_PATH = os.path.join(MODEL_DIR, 'model.joblib')
LE_PATH = os.path.join(MODEL_DIR, 'label_encoder.joblib')

if os.path.exists(MODEL_PATH) and os.path.exists(LE_PATH):
    model = joblib.load(MODEL_PATH)
    label_encoder = joblib.load(LE_PATH)
else:
    model = None
    label_encoder = None
    print("Warning: Model or Label Encoder not found. Please train the model first.")

class PredictionRequest(BaseModel):
    crop_type: str
    rainfall: int
    land_size: float
    loan_amount: int
    market_trend: int

@app.post("/api/predict")
async def predict_risk(req: PredictionRequest):
    if model is None or label_encoder is None:
        raise HTTPException(status_code=500, detail="Model not trained yet.")
        
    try:
        # Encode crop type
        crop_encoded = label_encoder.transform([req.crop_type])[0]
        
        # Prepare input array
        # Features: ['crop_type_encoded', 'rainfall', 'land_size', 'loan_amount', 'market_trend']
        features = np.array([[crop_encoded, req.rainfall, req.land_size, req.loan_amount, req.market_trend]])
        
        # Predict
        prediction = model.predict(features)[0]
        
        # Explainability: Since it's a decision tree, we can use feature importances 
        # to loosely explain the result, or we can write a custom heuristic explainer 
        # based on our knowledge of the data generation rules.
        importances = model.feature_importances_
        feature_names = ['Crop Type', 'Rainfall', 'Land Size', 'Loan Amount', 'Market Trend']
        
        # Calculate a "contribution" factor just for show based on importance * normalized input value
        # But a simpler and more intuitive explainability for end users is to check thresholds
        key_factors = []
        loan_per_acre = req.loan_amount / req.land_size
        
        if loan_per_acre > 100000:
            key_factors.append("High loan amount relative to land size increases risk.")
        else:
            key_factors.append("Loan amount is well-supported by land size.")
            
        if req.rainfall < 400:
            key_factors.append("Low rainfall (drought risk) negatively impacts crop yield.")
        elif req.rainfall > 1200:
            key_factors.append("Excessive rainfall (flood risk) negatively impacts crop yield.")
        else:
            key_factors.append("Optimal rainfall conditions for agriculture.")
            
        if req.market_trend <= 4:
            key_factors.append("Poor market trends indicate lower expected returns.")
        elif req.market_trend >= 8:
            key_factors.append("Favorable market conditions improve risk profile.")
            
        factors_str = json.dumps(key_factors)
        
        # Save to DB
        insert_prediction(
            req.crop_type, 
            req.rainfall, 
            req.land_size, 
            req.loan_amount, 
            req.market_trend, 
            prediction, 
            factors_str
        )
        
        return {
            "prediction": prediction,
            "key_factors": key_factors
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/records")
async def get_records():
    records = fetch_all_records()
    for r in records:
        try:
            r['key_factors'] = json.loads(r['key_factors'])
        except:
            r['key_factors'] = []
    return records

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

@app.get("/api/metrics")
async def get_metrics():
    return fetch_metrics()

# Serve static frontend
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'frontend')
os.makedirs(FRONTEND_DIR, exist_ok=True)
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8080, reload=True)
