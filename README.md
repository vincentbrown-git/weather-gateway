# Weather Gateway

A multi-service microservice demo deployed to AWS EKS via Terraform and GitHub Actions.

## Architecture
- **nginx** — reverse proxy / edge
- **backend** (Python/FastAPI) — caches weather forecasts in Redis
- **upstream-mock** (Python/FastAPI) — simulates a slow/flaky external weather provider
- **Redis** — cache layer

## Run locally
```bash
docker compose up --build
```
Then `curl http://localhost:8080/api/forecast?city=Boston`.