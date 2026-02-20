from __future__ import annotations

from fastapi import APIRouter, File, UploadFile

from app.schemas import (
    Component,
    ComponentAttributes,
    ComponentType,
    DisplayHint,
    IngestResponse,
    Mesh,
    PipelineGraph,
    Vec3,
)
from app.step_importer import try_step_bytes_to_mesh
from app.step_recognition import recognize_components_from_step

router = APIRouter(tags=["ingest"])


@router.post("/ingest/step", response_model=IngestResponse)
async def ingest_step(file: UploadFile = File(...)):
    content = await file.read()

    # MVP: parse STEP to triangle mesh if OCC bindings exist.
    mesh, warnings = try_step_bytes_to_mesh(content)

    # Try feature recognition (pipes/elbows) if OCC is available.
    recognized_components = []
    try:
        # We need a path; reuse the same temp file approach as tessellation.
        # To keep it simple, write the uploaded content to a temp file again.
        import hashlib
        import os
        import tempfile

        sha = hashlib.sha256(content).hexdigest()[:12]
        with tempfile.TemporaryDirectory() as tmpdir:
            step_path = os.path.join(tmpdir, f"upload-{sha}.step")
            with open(step_path, "wb") as f:
                f.write(content)

            comps, rec_warnings = recognize_components_from_step(step_path)
            recognized_components = comps
            warnings.extend(rec_warnings)
    except ModuleNotFoundError:
        warnings.append(
            "STEP recognition skipped: OpenCascade bindings not installed (pythonocc-core)."
        )
    except Exception as e:  # noqa: BLE001
        warnings.append(f"STEP recognition failed: {type(e).__name__}: {e}")

    if recognized_components:
        graph = PipelineGraph(components=recognized_components, connections=[])
    else:
        # Fallback synthetic graph so UI remains demo-able.
        graph = PipelineGraph(
            components=[
                Component(
                    id="cmp-pipe-1",
                    type=ComponentType.pipe,
                    name="Pipe-01",
                    attributes=ComponentAttributes(diameter_mm=100, material="CS", wall_thickness_mm=6.0),
                    display=DisplayHint(centroid=Vec3(x=0.0, y=0.0, z=0.0)),
                ),
                Component(
                    id="cmp-elbow-1",
                    type=ComponentType.elbow,
                    name="Elbow-01",
                    attributes=ComponentAttributes(diameter_mm=100, material="SS", angle_deg=90),
                    display=DisplayHint(centroid=Vec3(x=1.0, y=0.0, z=0.0)),
                ),
                Component(
                    id="cmp-valve-1",
                    type=ComponentType.valve,
                    name="Valve-01",
                    attributes=ComponentAttributes(diameter_mm=100, material="CS"),
                    display=DisplayHint(centroid=Vec3(x=2.0, y=0.0, z=0.0)),
                ),
                Component(
                    id="cmp-tee-1",
                    type=ComponentType.tee,
                    name="Tee-01",
                    attributes=ComponentAttributes(diameter_mm=80, material="CS"),
                    display=DisplayHint(centroid=Vec3(x=1.0, y=0.0, z=1.0)),
                ),
                Component(
                    id="cmp-flange-1",
                    type=ComponentType.flange,
                    name="Flange-01",
                    attributes=ComponentAttributes(diameter_mm=100, material="CS"),
                    display=DisplayHint(centroid=Vec3(x=0.0, y=0.0, z=1.0)),
                ),
            ],
            connections=[],
        )

    return IngestResponse(
        source_format="step",
        filename=file.filename or "model.step",
        mesh=mesh,
        graph=graph,
        warnings=warnings,
    )
