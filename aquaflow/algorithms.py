"""Core graph algorithms for AquaFlow: maximum flow and bottleneck analysis."""
from collections import deque
from dataclasses import dataclass
from typing import Dict, List, Tuple, Any

@dataclass
class Edge:
    to: int
    rev: int
    capacity: float
    original: float

class Dinic:
    """Dinic's maximum-flow algorithm with residual edges."""
    def __init__(self, n: int):
        self.graph: List[List[Edge]] = [[] for _ in range(n)]

    def add_edge(self, u: int, v: int, capacity: float):
        if capacity < 0:
            raise ValueError("Pipeline capacity cannot be negative")
        forward = Edge(v, len(self.graph[v]), float(capacity), float(capacity))
        backward = Edge(u, len(self.graph[u]), 0.0, 0.0)
        self.graph[u].append(forward)
        self.graph[v].append(backward)

    def max_flow(self, source: int, sink: int) -> float:
        total = 0.0
        n = len(self.graph)
        while True:
            level = [-1] * n
            q = deque([source])
            level[source] = 0
            while q:
                u = q.popleft()
                for e in self.graph[u]:
                    if e.capacity > 1e-9 and level[e.to] < 0:
                        level[e.to] = level[u] + 1
                        q.append(e.to)
            if level[sink] < 0:
                break
            it = [0] * n

            def send(u: int, pushed: float) -> float:
                if pushed <= 1e-9:
                    return 0.0
                if u == sink:
                    return pushed
                while it[u] < len(self.graph[u]):
                    e = self.graph[u][it[u]]
                    if e.capacity > 1e-9 and level[e.to] == level[u] + 1:
                        amount = send(e.to, min(pushed, e.capacity))
                        if amount > 1e-9:
                            e.capacity -= amount
                            self.graph[e.to][e.rev].capacity += amount
                            return amount
                    it[u] += 1
                return 0.0

            while True:
                pushed = send(source, float('inf'))
                if pushed <= 1e-9:
                    break
                total += pushed
        return total


def solve_distribution(network: Dict[str, Any]) -> Dict[str, Any]:
    """Maximize total delivered flow, respecting pipeline capacities and zone demands.

    Each destination is connected to a synthetic super-sink with capacity equal to
    its demand. This ensures no destination receives more than it requests.
    """
    nodes = network.get("nodes", [])
    pipelines = network.get("pipelines", [])
    source = network.get("source")
    if not nodes or source is None:
        raise ValueError("Network must contain nodes and a source")
    node_ids = [n["id"] for n in nodes]
    if len(node_ids) != len(set(node_ids)):
        raise ValueError("Node IDs must be unique")
    if source not in node_ids:
        raise ValueError("Source must refer to an existing node")
    index = {node_id: i for i, node_id in enumerate(node_ids)}
    destinations = [n for n in nodes if n.get("type") == "destination"]
    if not destinations:
        raise ValueError("At least one destination node is required")
    super_sink = len(nodes)
    solver = Dinic(len(nodes) + 1)
    for p in pipelines:
        if p["from"] not in index or p["to"] not in index:
            raise ValueError(f"Pipeline {p.get('id', '')} references an unknown node")
        solver.add_edge(index[p["from"]], index[p["to"]], float(p["capacity"]))
    for d in destinations:
        demand = float(d.get("demand", 0))
        if demand < 0:
            raise ValueError("Destination demand cannot be negative")
        solver.add_edge(index[d["id"]], super_sink, demand)

    total = solver.max_flow(index[source], super_sink)
    pipeline_results = []
    # Original forward edges are identifiable by their original capacity.
    for u_idx, u_edges in enumerate(solver.graph[:len(nodes)]):
        for e in u_edges:
            if e.original > 0 and e.to < len(nodes):
                used = e.original - e.capacity
                pipeline_results.append({
                    "pipeline_id": next((p["id"] for p in pipelines
                        if index[p["from"]] == u_idx and index[p["to"]] == e.to
                        and abs(float(p["capacity"]) - e.original) < 1e-9), "pipeline"),
                    "from": node_ids[u_idx], "to": node_ids[e.to],
                    "capacity": round(e.original, 3), "flow": round(used, 3),
                    "remaining": round(e.capacity, 3),
                    "utilization_percent": round((used / e.original) * 100, 2)
                })
    # Calculate delivered flow at each destination from its synthetic sink edge.
    destination_results = []
    for d in destinations:
        d_idx = index[d["id"]]
        sink_edge = next(e for e in solver.graph[d_idx] if e.to == super_sink)
        delivered = sink_edge.original - sink_edge.capacity
        demand = float(d.get("demand", 0))
        destination_results.append({
            "id": d["id"], "name": d.get("name", d["id"]),
            "demand": round(demand, 3), "delivered": round(delivered, 3),
            "shortfall": round(max(0.0, demand - delivered), 3),
            "satisfaction_percent": round((delivered / demand) * 100, 2) if demand else 100.0
        })
    total_demand = sum(float(d.get("demand", 0)) for d in destinations)
    return {
        "total_flow": round(total, 3), "total_demand": round(total_demand, 3),
        "unmet_demand": round(max(0.0, total_demand - total), 3),
        "network_efficiency_percent": round((total / total_demand) * 100, 2) if total_demand else 100.0,
        "destinations": destination_results,
        "pipelines": pipeline_results,
        "algorithm": "Dinic's Maximum Flow",
        "complexity": "O(V^2 E) general bound; often faster on practical networks"
    }


def compare_pipeline_failure(network: Dict[str, Any], failed_pipeline_id: str) -> Dict[str, Any]:
    """Re-solve after removing one pipeline; reports impact on network throughput."""
    baseline = solve_distribution(network)
    modified = {**network, "pipelines": [p for p in network["pipelines"] if p["id"] != failed_pipeline_id]}
    if len(modified["pipelines"]) == len(network["pipelines"]):
        raise ValueError(f"Unknown pipeline ID: {failed_pipeline_id}")
    after = solve_distribution(modified)
    loss = baseline["total_flow"] - after["total_flow"]
    return {"failed_pipeline": failed_pipeline_id, "baseline_flow": baseline["total_flow"],
            "flow_after_failure": after["total_flow"], "flow_loss": round(loss, 3),
            "resilience_percent": round((after["total_flow"] / baseline["total_flow"]) * 100, 2)
                if baseline["total_flow"] else 100.0,
            "updated_solution": after}
