from pathlib import Path
import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="CampusCycle API")
model = joblib.load(Path(__file__).parent / "model.joblib")

class RideInput(BaseModel):
    holiday: int = Field(ge=0, le=1)
    workingday: int = Field(ge=0, le=1)
    weather: int = Field(ge=1, le=4)
    temp: float
    humidity: float = Field(ge=0, le=100)
    windspeed: float = Field(ge=0)
    hour: int = Field(ge=0, le=23)
    month: int = Field(ge=1, le=12)
    year: int = Field(ge=2011, le=2012)

@app.get("/")
def home():
    return {"status": "CampusCycle API is running"}

@app.post("/predict")
def predict(ride: RideInput):
    row = ride.model_dump()
    row["season"] = (ride.month - 1) // 3 + 1
    value = model.predict(pd.DataFrame([row]))[0]
    return {"predicted_rentals": max(0, round(float(value)))}