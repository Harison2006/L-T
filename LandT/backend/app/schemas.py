from __future__ import annotations

from enum import Enum
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


class ComponentType(str, Enum):
    pipe = "pipe"
    elbow = "elbow"
    valve = "valve"
    tee = "tee"
    flange = "flange"
    unknown = "unknown"


class Vec3(BaseModel):
    x: float
    y: float
    z: float


class Mesh(BaseModel):
    # positions: flat array [x1,y1,z1,x2,y2,z2,...]
    positions: list[float] = Field(default_factory=list)
    # indices: triangles indices into positions/3
    indices: list[int] = Field(default_factory=list)


class DisplayHint(BaseModel):
    centroid: Vec3


class ComponentAttributes(BaseModel):
    diameter_mm: Optional[float] = None
    material: Optional[str] = None
    wall_thickness_mm: Optional[float] = None
    angle_deg: Optional[float] = None


class Component(BaseModel):
    id: str
    type: ComponentType
    name: Optional[str] = None
    attributes: ComponentAttributes = Field(default_factory=ComponentAttributes)
    display: Optional[DisplayHint] = None


class Connection(BaseModel):
    a_component_id: str
    b_component_id: str
    # For MVP we keep it simple; later: port ids
    gap_mm: Optional[float] = None


class PipelineGraph(BaseModel):
    components: list[Component] = Field(default_factory=list)
    connections: list[Connection] = Field(default_factory=list)


class IngestResponse(BaseModel):
    source_format: Literal["step"]
    filename: str
    mesh: Mesh
    graph: PipelineGraph
    warnings: list[str] = Field(default_factory=list)


class Severity(str, Enum):
    critical = "critical"
    warning = "warning"
    info = "info"


class Issue(BaseModel):
    code: str
    severity: Severity
    message: str
    component_id: Optional[str] = None
    details: dict[str, Any] = Field(default_factory=dict)


class Suggestion(BaseModel):
    message: str
    component_id: Optional[str] = None
    # For UI: show quick action parameters
    params: dict[str, Any] = Field(default_factory=dict)


class HydraulicInputs(BaseModel):
    # user-provided
    flow_rate_lps: float = Field(..., gt=0)
    fluid_density_kg_m3: float = 998.0
    fluid_dynamic_viscosity_pa_s: float = 0.001


class Tolerances(BaseModel):
    elbow_angle_deg: float = 2.0
    endpoint_gap_mm: float = 1.0


class AnalyzeRequest(BaseModel):
    graph: PipelineGraph
    hydraulics: HydraulicInputs
    tolerances: Tolerances = Field(default_factory=Tolerances)


class AnalyzeResponse(BaseModel):
    issues: list[Issue] = Field(default_factory=list)
    suggestions: list[Suggestion] = Field(default_factory=list)
    health_score: float = Field(..., ge=0, le=100)
