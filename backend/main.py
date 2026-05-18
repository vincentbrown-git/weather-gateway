import os
import httpx
import redis
from fastapi import FastAPI, HTTPException

app = FastAPI()

UPSTREAM_URL = os.getenv("UPSTREAM_URL", "http://upstream-mock:9000")
REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", None)
CACHE_TTL = int(os.getenv("CACHE_TTL", "60"))     # seconds
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")

# Connect to Redis (lazy — don't crash startup if Redis isn't reachable yet)
try:
    cache = redis.Redis(
        host=REDIS_HOST,
        port=REDIS_PORT,
        password=REDIS_PASSWORD,
        decode_responses=True,
        socket_connect_timeout=2,
    )
    cache.ping()
    print("Redis connected")
except Exception as e:
    print(f"Redis unavailable on startup: {e}")
    cache = None

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/version")
def version():
    return {"version": APP_VERSION}

@app.get("/forecast")
def forecast(city: str = "London"):
    cache_key = f"forecast:{city.lower()}"

    # 1. Try the cache first
    if cache:
        try:
            cached = cache.get(cache_key)
            if cached:
                return {"source": "cache", "city": city, "data": cached}
        except Exception as e:
            print(f"Cache read failed: {e}")

    # 2. Cache miss → call the upstream
    try:
        with httpx.Client(timeout=30.0) as client:
            r = client.get(f"{UPSTREAM_URL}/weather", params={"city": city})
            r.raise_for_status()
            data = r.text
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Upstream unavailable: {e}")

    # 3. Store the upstream's response in the cache for next time
    if cache:
        try:
            cache.setex(cache_key, CACHE_TTL, data)
        except Exception as e:
            print(f"Cache write failed: {e}")

    return {"source": "upstream", "city": city, "data": data}