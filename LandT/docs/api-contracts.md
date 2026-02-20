# API contracts (MVP)

Base URL: `http://localhost:8000/api`

## 1) Ingest STEP

`POST /ingest/step`

- Content-Type: `multipart/form-data`
- Field: `file` (a `.step`/`.stp` file)

Response: `IngestResponse`

### IngestResponse (shape)
```json
{
  "source_format": "step",
  "filename": "sample.step",
  "mesh": {
    "positions": [0,0,0, 1,0,0, 0,1,0],
    "indices": [0,1,2]
  },
  "graph": {
    "components": [
      {
        "id": "cmp-1",
        "type": "pipe",
        "name": "Pipe-01",
        "attributes": {
          "diameter_mm": 100,
          "material": "CS",
          "wall_thickness_mm": 6.0,
          "angle_deg": null
        },
        "display": { "centroid": {"x": 0, "y": 0, "z": 0} }
      }
    ],
    "connections": [
      {"a_component_id": "cmp-1", "b_component_id": "cmp-2", "gap_mm": 0.6}
    ]
  },
  "warnings": []
}
```

Notes:
- `mesh` is a simple triangle mesh for viewer rendering.
- `graph` is the engineering representation (components + topology).

## 2) Analyze

`POST /analyze`

Request: `AnalyzeRequest`
```json
{
  "graph": {"components": [], "connections": []},
  "hydraulics": {
    "flow_rate_lps": 18,
    "fluid_density_kg_m3": 998,
    "fluid_dynamic_viscosity_pa_s": 0.001
  },
  "tolerances": {
    "elbow_angle_deg": 2.0,
    "endpoint_gap_mm": 1.0
  }
}
```

Response: `AnalyzeResponse`
```json
{
  "issues": [
    {
      "code": "ELBOW_ANGLE_OUT_OF_TOL",
      "severity": "warning",
      "message": "Elbow deviates by +2.4°",
      "component_id": "cmp-12",
      "details": {"expected": 90, "actual": 92.4, "deviation": 2.4}
    }
  ],
  "suggestions": [
    {
      "message": "Rotate 2.4° clockwise.",
      "component_id": "cmp-12",
      "params": {"axis": "local", "delta_deg": -2.4}
    }
  ],
  "health_score": 84.0
}
```

## JSON Schema (source of truth)
The canonical schema is defined by Pydantic models in `backend/app/schemas.py`.
