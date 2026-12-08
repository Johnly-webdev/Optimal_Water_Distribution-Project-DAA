DEMO_NETWORK = {
    "name": "North City Water Grid",
    "unit": "ML/day",
    "source": "reservoir",
    "nodes": [
        {"id": "reservoir", "name": "Main Reservoir", "type": "source"},
        {"id": "plant", "name": "Treatment Plant", "type": "treatment"},
        {"id": "junction_a", "name": "North Junction", "type": "junction"},
        {"id": "junction_b", "name": "South Junction", "type": "junction"},
        {"id": "zone_n", "name": "North Residential Zone", "type": "destination", "demand": 35},
        {"id": "zone_s", "name": "South Residential Zone", "type": "destination", "demand": 30},
        {"id": "hospital", "name": "Central Hospital", "type": "destination", "demand": 20}
    ],
    "pipelines": [
        {"id": "P1", "from": "reservoir", "to": "plant", "capacity": 80},
        {"id": "P2", "from": "plant", "to": "junction_a", "capacity": 45},
        {"id": "P3", "from": "plant", "to": "junction_b", "capacity": 40},
        {"id": "P4", "from": "junction_a", "to": "zone_n", "capacity": 35},
        {"id": "P5", "from": "junction_a", "to": "hospital", "capacity": 15},
        {"id": "P6", "from": "junction_b", "to": "zone_s", "capacity": 30},
        {"id": "P7", "from": "junction_b", "to": "hospital", "capacity": 10}
    ]
}
