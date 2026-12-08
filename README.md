# AquaFlow — Optimal Water Distribution and Flow Management System

A DAA mini project that models a water supply network as a directed capacitated graph and maximizes delivered water using **Dinic's Maximum Flow algorithm**.

## Features
- Graph model for reservoirs, treatment plants, junctions and destination zones.
- Pipeline capacity constraints and destination demand limits.
- Maximum-flow calculation using a residual graph and level graphs.
- Destination-wise delivery and shortfall report.
- Pipeline utilization audit.
- Pipeline outage simulation and network resilience comparison.
- FastAPI backend and lightweight browser dashboard.

## Requirements
- Python 3.10+
- pip

## Run on Windows PowerShell
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn aquaflow.main:app --reload
```
Open http://127.0.0.1:8000. API documentation is available at http://127.0.0.1:8000/docs.

## Run tests
```powershell
python -m unittest discover -s tests -v
```

## API
- `GET /api/health` — service health.
- `GET /api/demo` — sample city network.
- `POST /api/solve` — submit a network JSON document and receive the optimal flow allocation.
- `POST /api/failure/{pipeline_id}` — remove a pipeline temporarily and measure throughput impact. Supply the network JSON as the request body.

## Input model
A network contains `source`, `nodes`, and `pipelines`. Each destination node has a `demand`. Each pipeline has `from`, `to`, and `capacity`. Capacities and demands use the same unit (the demo uses ML/day).

## Algorithm
A synthetic super-sink is connected to every destination with an edge whose capacity equals that destination's demand. Dinic's algorithm then computes the maximum flow from the source to this super-sink. This construction maximizes total delivered water while enforcing both pipeline capacities and destination demand limits.

**Complexity:** Dinic's algorithm has a general bound of O(V²E) for arbitrary directed networks. The network transformation adds one vertex and one edge per destination.

## Important modelling assumption
This is a steady-state, single-period flow model. It does not model pressure, elevation, water quality, leakage, pump energy, time-varying demand or hydraulic transients. Those would require a hydraulic/network simulation layer beyond the core DAA maximum-flow problem.
