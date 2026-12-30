import os
from pathlib import Path
from typing import Literal
import joblib
import pandas as pd
from campus_analytics import chart_summaries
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
    from typing import Literal
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(CORSMiddleware, allow_origins=[s.strip() for s in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",") if s.strip()],
                   allow_methods=["*"], allow_headers=["*"])

import base64
import gzip
from io import BytesIO

local_csv = Path(__file__).parent.parent / "train.csv"
secret_encoded = Path("/etc/secrets/train.csv.gz.b64")
secret_csv = Path("/etc/secrets/train.csv")
if local_csv.exists():
    df = pd.read_csv(local_csv)
elif secret_encoded.exists():
    compressed = base64.b64decode(secret_encoded.read_bytes(), validate=True)
    df = pd.read_csv(BytesIO(gzip.decompress(compressed)))
elif secret_csv.exists():
    df = pd.read_csv(secret_csv)
else:
    raise FileNotFoundError("CampusCycle training dataset is missing")

def filtered(season=None, workingday=None, weather=None, start=None, end=None):
    d = df
    for column, value in [("season", season), ("workingday", workingday), ("weather", weather)]:
        if value is not None:
            d = d[d[column] == value]
    if start:
        d = d[d["datetime"].str[:10] >= start]
    if end:
        d = d[d["datetime"].str[:10] <= end]
    return d

@app.get("/summary")
def summary(season: int | None = None, workingday: int | None = None,
            weather: int | None = None, start: str | None = None, end: str | None = None):
    d = filtered(season, workingday, weather, start, end)
    if d.empty:
        return {"kpis": None, "hourly": [], "monthly": []}
    hour = d["datetime"].str[11:13].astype(int).rename("hour")
    month = d["datetime"].str[:7].rename("month")
    hourly = d.groupby(hour)["count"].mean().round(1)
    monthly = d.groupby(month)["count"].sum()
    return {
        "kpis": {
            "total_rentals": int(d["count"].sum()),
            "average_per_hour": round(float(d["count"].mean()), 1),
            "peak_hour": int(hourly.idxmax()),
            "first_date": d["datetime"].min()[:10],
            "last_date": d["datetime"].max()[:10],
        },
        **chart_summaries(d),
        "hourly": hourly.reset_index().to_dict("records"),
        "monthly": monthly.reset_index().to_dict("records"),
    }

@app.get("/records")
def records(page: int = 1, sort_by: Literal["datetime", "count", "temp", "humidity"] = "datetime",
            descending: bool = False, search: str = ""):
    d = df[df["datetime"].str.contains(search, regex=False)]
    d = d.sort_values(sort_by, ascending=not descending)
    start = (max(page, 1) - 1) * 20
    return {"total": len(d), "rows": d.iloc[start:start + 20].to_dict("records")}

from rag import router, set_dataset
set_dataset(df)
app.include_router(router)
