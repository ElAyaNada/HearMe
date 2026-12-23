import os
import os
from functools import lru_cache

import joblib
from fastapi import FastAPI
from prometheus_client import Counter
from prometheus_fastapi_instrumentator import Instrumentator
from pydantic import BaseModel, Field

from app.features import NB_FEATURES, normalize

app = FastAPI(title="HearMe API")

Instrumentator().instrument(app).expose(app)

PREDICTIONS = Counter(
    "hearme_predictions_total",
    "Number of letter predictions",
    ["classe"],
)


class LandmarksInput(BaseModel):
    coords: list[float] = Field(min_length=NB_FEATURES, max_length=NB_FEATURES)


@lru_cache
def get_model():
    return joblib.load("model.joblib")


@app.get("/")
def home():
    return {"message": "HearMe API"}


@app.get("/health")
def health():
    get_model()
    return {"status": "UP"}


@app.post("/predict")
def predict(data: LandmarksInput):
    model = get_model()
    letter = str(model.predict([normalize(data.coords)])[0])
    PREDICTIONS.labels(classe=letter).inc()
    return {"letter": letter}
