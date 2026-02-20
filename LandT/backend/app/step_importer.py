from __future__ import annotations

import hashlib
import os
import tempfile
from typing import Tuple

from app.schemas import Mesh


def try_step_bytes_to_mesh(content: bytes) -> Tuple[Mesh, list[str]]:
    """Best-effort STEP->triangle mesh.

    - If OpenCascade bindings are available, tessellate the STEP and return triangles.
    - If not, return empty mesh with warnings so frontend still runs.

    NOTE (Windows): pythonocc-core is usually installed via conda-forge rather than pip.
    """

    sha = hashlib.sha256(content).hexdigest()[:12]

    warnings: list[str] = []
    with tempfile.TemporaryDirectory() as tmpdir:
        step_path = os.path.join(tmpdir, f"upload-{sha}.step")
        with open(step_path, "wb") as f:
            f.write(content)

        try:
            mesh = _occ_step_to_mesh(step_path)
            return mesh, warnings
        except ModuleNotFoundError:
            warnings.append(
                "STEP tessellation skipped: OpenCascade bindings not installed. "
                "Install via conda-forge (recommended) and restart backend."
            )
            return Mesh(), warnings
        except Exception as e:  # noqa: BLE001
            warnings.append(f"STEP tessellation failed: {type(e).__name__}: {e}")
            return Mesh(), warnings


def _occ_step_to_mesh(step_path: str) -> Mesh:
    # Lazy import so backend can run without OCC.
    from OCC.Core.BRep import BRep_Tool
    from OCC.Core.BRepMesh import BRepMesh_IncrementalMesh
    from OCC.Core.STEPControl import STEPControl_Reader
    from OCC.Core.TopAbs import TopAbs_FACE
    from OCC.Core.TopExp import TopExp_Explorer
    from OCC.Core.TopLoc import TopLoc_Location

    reader = STEPControl_Reader()
    status = reader.ReadFile(step_path)
    if status != 1:
        raise ValueError("STEP reader failed")

    reader.TransferRoots()
    shape = reader.OneShape()

    # Tessellate the whole shape.
    BRepMesh_IncrementalMesh(shape, 0.5)  # deflection in model units

    positions: list[float] = []
    indices: list[int] = []

    vertex_map: dict[tuple[float, float, float], int] = {}

    def _add_vertex(x: float, y: float, z: float) -> int:
        key = (round(x, 6), round(y, 6), round(z, 6))
        if key in vertex_map:
            return vertex_map[key]
        idx = len(positions) // 3
        positions.extend([x, y, z])
        vertex_map[key] = idx
        return idx

    exp = TopExp_Explorer(shape, TopAbs_FACE)
    while exp.More():
        face = exp.Current()
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation(face, loc)
        if tri is None:
            exp.Next()
            continue

        nodes = tri.Nodes()
        triangles = tri.Triangles()

        # OCC arrays are 1-based.
        for i in range(1, triangles.Length() + 1):
            t = triangles.Value(i)
            n1, n2, n3 = t.Get()

            p1 = nodes.Value(n1).Transformed(loc.Transformation())
            p2 = nodes.Value(n2).Transformed(loc.Transformation())
            p3 = nodes.Value(n3).Transformed(loc.Transformation())

            i1 = _add_vertex(p1.X(), p1.Y(), p1.Z())
            i2 = _add_vertex(p2.X(), p2.Y(), p2.Z())
            i3 = _add_vertex(p3.X(), p3.Y(), p3.Z())

            indices.extend([i1, i2, i3])

        exp.Next()

    return Mesh(positions=positions, indices=indices)
