from __future__ import annotations

import math

from fastapi import APIRouter

from app.schemas import AnalyzeRequest, AnalyzeResponse, ComponentType, Issue, Severity, Suggestion

router = APIRouter(tags=["analysis"])


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze(req: AnalyzeRequest):
    issues: list[Issue] = []
    suggestions: list[Suggestion] = []

    # MVP: if we don't yet have per-elbow geometry, we validate the *inputs* and the *graph shape*.
    if req.hydraulics.flow_rate_lps <= 0:
        issues.append(
            Issue(
                code="HYD_FLOW_RATE_INVALID",
                severity=Severity.critical,
                message="Flow rate must be > 0.",
            )
        )

    # Example rule: warn if nothing is classified.
    has_known = any(c.type != "unknown" for c in req.graph.components)
    if not has_known:
        issues.append(
            Issue(
                code="COMPONENTS_NOT_CLASSIFIED",
                severity=Severity.warning,
                message="Components are not yet classified into pipe/elbow/valve. Run STEP feature recognition (Sprint-2).",
            )
        )
        suggestions.append(
            Suggestion(
                message="Enable STEP feature recognition to auto-detect pipes and elbows.",
                params={"next": "recognition"},
            )
        )

    # Basic geometric validation (attribute-based MVP): elbow angle sanity.
    # Later: compute from vectors extracted from STEP centerlines.
    tol = req.tolerances.elbow_angle_deg
    for c in req.graph.components:
        if getattr(c, "type", None) != ComponentType.elbow:
            continue
        angle = getattr(getattr(c, "attributes", None), "angle_deg", None)
        if angle is None:
            continue

        canonical = [45.0, 90.0]
        nearest = min(canonical, key=lambda a: abs(a - float(angle)))
        deviation = float(angle) - nearest
        if abs(deviation) > tol:
            issues.append(
                Issue(
                    code="ELBOW_ANGLE_OUT_OF_TOL",
                    severity=Severity.warning,
                    message=f"Elbow deviates by {deviation:+.1f}° from {nearest:.0f}°.",
                    component_id=c.id,
                    details={
                        "expected": nearest,
                        "actual": float(angle),
                        "deviation": deviation,
                        "tolerance": tol,
                    },
                )
            )
            suggestions.append(
                Suggestion(
                    message=f"Rotate {abs(deviation):.1f}° {'counter-clockwise' if deviation > 0 else 'clockwise'} to match {nearest:.0f}°.",
                    component_id=c.id,
                    params={"delta_deg": -deviation, "target_deg": nearest},
                )
            )

        # Optimization hint for 90° elbows (rule-based, hydraulic engine comes later).
        if abs(float(angle) - 90.0) <= tol and req.hydraulics.flow_rate_lps > 0:
            suggestions.append(
                Suggestion(
                    message="Consider replacing one 90° elbow with two 45° elbows to reduce head loss (rule-of-thumb).",
                    component_id=c.id,
                    params={"option": "replace_90_with_2x45"},
                )
            )

    # Health score (simple): start from 100 and subtract weighted penalties.
    penalty = 0
    for issue in issues:
        if issue.severity == Severity.critical:
            penalty += 30
        elif issue.severity == Severity.warning:
            penalty += 10
        else:
            penalty += 2

    health_score = max(0.0, 100.0 - penalty)
    # Keep 1 decimal
    health_score = math.floor(health_score * 10) / 10.0

    return AnalyzeResponse(issues=issues, suggestions=suggestions, health_score=health_score)
