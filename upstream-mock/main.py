import os
import random
import time
from fastapi import FastAPI, HTTPException

app = FastAPI()

LATENCY_MS = int(os.getenv("UPSTREAM_LATENCY_MS", "100"))
FAILURE_RATE = float(os.getenv("UPSTREAM_FAILURE_RATE", "0.0"))

CONDITIONS = ["sunny", "cloudy", "rainy", "snowy", "windy"]

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/weather")
def weather(city: str = "London"):
    time.sleep(LATENCY_MS / 1000.0)               # simulate slow upstream
    if random.random() < FAILURE_RATE:
        raise HTTPException(status_code=500, detail="Simulated upstream failure")
    return {
        "city": city,
        "condition": random.choice(CONDITIONS),
        "temperature_c": random.randint(-10, 35),
        "humidity_pct": random.randint(20, 95),
    }