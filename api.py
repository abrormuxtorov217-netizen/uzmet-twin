from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import pandas as pd

app = FastAPI(title="O'zmetkombinat AI Predictive Maintenance API")

clf_model = joblib.load("fault_classifier.pkl")
reg_model = joblib.load("rul_regressor.pkl")

class SensorData(BaseModel):
    rms: float
    peak: float
    kurtosis: float
    skewness: float
    crest_factor: float

@app.get("/")
def home():
    return {"status": "online", "message": "O'zmetkombinat AI API ishlamoqda"}

@app.post("/predict")
def predict_motor_health(data: SensorData):
    input_df = pd.DataFrame([{
        "rms": data.rms,
        "peak": data.peak,
        "kurtosis": data.kurtosis,
        "skewness": data.skewness,
        "crest_factor": data.crest_factor
    }])
    
    status_pred = int(clf_model.predict(input_df)[0])
    fault_prob = float(clf_model.predict_proba(input_df)[0][1]) * 100
    rul_pred = float(reg_model.predict(input_df)[0])
    
    if status_pred == 1 or fault_prob > 60:
        alert_level = "CRITICAL"
        recommendation = "DIQQAT! Podshipnikda yemirilish aniqlandi. Rejali ta'mirlashni boshlang!"
    elif fault_prob > 30:
        alert_level = "WARNING"
        recommendation = "Ogohlantirish: Tebranish oshmoqda. Dvigatelni nazoratga oling."
    else:
        alert_level = "NORMAL"
        recommendation = "Dvigatel me'yorida ishlamoqda."
        
    return {
        "fault_detected": bool(status_pred),
        "fault_probability_percent": round(fault_prob, 1),
        "estimated_rul_hours": round(max(0.0, rul_pred), 1),
        "alert_level": alert_level,
        "recommendation": recommendation
    }
