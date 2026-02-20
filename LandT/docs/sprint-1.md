# Sprint 1 (Demo-ready MVP)

Goal: Upload STEP → show 3D viewer + metadata → run analysis with user flow-rate input.

## Deliverables
- Backend FastAPI running with:
  - `POST /api/ingest/step`
  - `POST /api/analyze`
- Frontend running with:
  - STEP upload control
  - Dual-view UI (3D left + data right)
  - Flow rate input + Analyze button
  - Issues + suggestions list

## Task breakdown
1) Frontend UI shell
   - Left: Three.js canvas
   - Right: tabs/sections: Selected object, Warnings, Analysis
2) Ingest wiring
   - upload → call `/ingest/step` → render mesh
   - display backend warnings
3) Selection wiring (MVP)
   - show component markers from `graph.components[].display.centroid`
   - click marker → show attributes in right panel
4) Analysis wiring
   - flow rate input (L/s)
   - call `/analyze` with graph + hydraulics
   - display issues + suggestions + health score

## Out of scope (Sprint-1)
- Full pipe/elbow/valve recognition from STEP
- IFC export / STEP rewrite
- Full hydraulic network solver
- PDF generation
