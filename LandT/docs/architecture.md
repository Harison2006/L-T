# Architecture (STEP + industrial piping + user flow-rate input)

## End-to-end flow
1) User uploads a STEP model
2) Backend ingests and returns:
   - triangle mesh for rendering
   - pipeline graph (components + connections)
3) Frontend renders the mesh (left) and shows metadata (right)
4) User enters flow rate (L/s) and runs analysis
5) Backend returns issues + suggestions + health score
6) Frontend highlights issues and supports reporting/export (later)

## Why split mesh vs graph?
- Mesh is for fast GPU rendering and picking.
- Graph is for engineering logic: connectivity, tolerance checks, hydraulic computations.

## MVP decisions
- STEP-only ingestion first (industrial piping CAD)
- Piping recognition initially stubbed; Sprint-2 adds feature recognition:
  - cylinders => pipes
  - tori => elbows
  - planar + cylinder assemblies => valves/flanges
- Flow rate is user input; other fluid properties have defaults but remain configurable.
