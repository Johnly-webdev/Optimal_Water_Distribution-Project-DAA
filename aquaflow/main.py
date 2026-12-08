from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from .algorithms import solve_distribution, compare_pipeline_failure
from .sample_data import DEMO_NETWORK

app = FastAPI(title="AquaFlow", description="Capacity-constrained water distribution optimization", version="1.0.0")
BASE = Path(__file__).resolve().parent.parent
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")

@app.get("/", response_class=HTMLResponse)
def home():
    return (BASE / "static" / "index.html").read_text(encoding="utf-8")

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "AquaFlow API"}

@app.get("/api/demo")
def demo():
    return DEMO_NETWORK

@app.post("/api/solve")
def solve(network: dict):
    try:
        return solve_distribution(network)
    except (ValueError, KeyError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.post("/api/failure/{pipeline_id}")
def failure(pipeline_id: str, network: dict = DEMO_NETWORK):
    try:
        return compare_pipeline_failure(network, pipeline_id)
    except (ValueError, KeyError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))
