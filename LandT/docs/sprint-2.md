# Sprint 2 (STEP Feature Recognition)

Goal: From STEP geometry, auto-detect primitive piping components for industrial models.

## What was added
- Heuristic recognition using OpenCascade (pythonocc-core):
  - Cylindrical faces => `pipe`
  - Toroidal faces => `elbow`
- Ingest endpoint now returns recognized components when available.

## How to enable
- Install OpenCascade python bindings (commonly via conda-forge).
- Start backend and upload a STEP file.

## Limitations (MVP)
- No unit normalization yet (diameter uses model units).
- No port detection / connectivity graph yet.
- No elbow angle extraction from centerlines yet (angle checks only run if `angle_deg` exists).

## Next
- Group faces into solids/components (reduce marker spam)
- Extract centerlines + ports
- Build connectivity edges + gap checks
