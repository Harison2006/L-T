from __future__ import annotations

from dataclasses import dataclass

from app.schemas import (
    Component,
    ComponentAttributes,
    ComponentType,
    DisplayHint,
    Vec3,
)


@dataclass(frozen=True)
class _Key:
    kind: str
    radius: float
    ax: float
    ay: float
    az: float
    cx: float
    cy: float
    cz: float


def recognize_components_from_step(step_path: str) -> tuple[list[Component], list[str]]:
    """Recognize piping-like primitives from a STEP file.

    MVP heuristics (industrial piping):
    - Cylindrical surfaces => `pipe`
    - Toroidal surfaces => `elbow`

    Notes:
    - This is a best-effort recognizer. Real production needs solid/feature grouping,
      centerline extraction, ports, and unit normalization.
    - Requires OpenCascade python bindings (pythonocc-core).
    """

    warnings: list[str] = []

    # Lazy imports so the backend can run without OCC.
    from OCC.Core.BRep import BRep_Tool
    from OCC.Core.BRepAdaptor import BRepAdaptor_Surface
    from OCC.Core.BRepGProp import brepgprop_SurfaceProperties
    from OCC.Core.GeomAbs import GeomAbs_Cylinder, GeomAbs_Torus
    from OCC.Core.GProp import GProp_GProps
    from OCC.Core.STEPControl import STEPControl_Reader
    from OCC.Core.TopAbs import TopAbs_FACE
    from OCC.Core.TopExp import TopExp_Explorer

    reader = STEPControl_Reader()
    status = reader.ReadFile(step_path)
    if status != 1:
        return [], ["STEP reader failed (cannot recognize components)."]

    reader.TransferRoots()
    shape = reader.OneShape()

    # Cluster faces into components by coarse primitive parameters.
    clusters: dict[_Key, dict[str, object]] = {}

    def _round(v: float, n: int) -> float:
        return float(round(v, n))

    exp = TopExp_Explorer(shape, TopAbs_FACE)
    while exp.More():
        face = exp.Current()

        try:
            adaptor = BRepAdaptor_Surface(face, True)
            st = adaptor.GetType()

            # Compute face centroid
            props = GProp_GProps()
            brepgprop_SurfaceProperties(face, props)
            c = props.CentreOfMass()

            cx, cy, cz = float(c.X()), float(c.Y()), float(c.Z())

            if st == GeomAbs_Cylinder:
                cyl = adaptor.Cylinder()
                axis = cyl.Axis().Direction()
                radius = float(cyl.Radius())

                key = _Key(
                    kind="cylinder",
                    radius=_round(radius, 3),
                    ax=_round(axis.X(), 3),
                    ay=_round(axis.Y(), 3),
                    az=_round(axis.Z(), 3),
                    cx=_round(cx, 1),
                    cy=_round(cy, 1),
                    cz=_round(cz, 1),
                )

                item = clusters.get(key)
                if item is None:
                    clusters[key] = {
                        "type": ComponentType.pipe,
                        "radius": radius,
                        "centroid": (cx, cy, cz),
                    }

            elif st == GeomAbs_Torus:
                tor = adaptor.Torus()
                axis = tor.Axis().Direction()
                radius = float(tor.MajorRadius())

                key = _Key(
                    kind="torus",
                    radius=_round(radius, 3),
                    ax=_round(axis.X(), 3),
                    ay=_round(axis.Y(), 3),
                    az=_round(axis.Z(), 3),
                    cx=_round(cx, 1),
                    cy=_round(cy, 1),
                    cz=_round(cz, 1),
                )

                item = clusters.get(key)
                if item is None:
                    clusters[key] = {
                        "type": ComponentType.elbow,
                        "radius": radius,
                        "centroid": (cx, cy, cz),
                    }

        except Exception as e:  # noqa: BLE001
            warnings.append(f"Recognition warning: {type(e).__name__}: {e}")

        exp.Next()

    components: list[Component] = []
    idx = 1

    # Units note (STEP could be mm/m). We do not convert in MVP.
    if clusters:
        warnings.append(
            "Recognition is heuristic and assumes STEP model units for radius/diameter (no unit conversion yet)."
        )

    for key, info in clusters.items():
        ctype = info["type"]  # type: ignore[assignment]
        radius = float(info["radius"])  # type: ignore[arg-type]
        cx, cy, cz = info["centroid"]  # type: ignore[misc]

        diameter = 2.0 * radius
        name = f"{ctype.value.capitalize()}-{idx:02d}"
        comp_id = f"cmp-{ctype.value}-{idx}"
        idx += 1

        components.append(
            Component(
                id=comp_id,
                type=ctype,
                name=name,
                attributes=ComponentAttributes(
                    diameter_mm=diameter,
                    # material/thickness unknown in MVP
                ),
                display=DisplayHint(centroid=Vec3(x=cx, y=cy, z=cz)),
            )
        )

    return components, warnings
