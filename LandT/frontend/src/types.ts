export type Vec3 = { x: number; y: number; z: number };

export type Mesh = {
  positions: number[];
  indices: number[];
};

export type ComponentAttributes = {
  diameter_mm?: number | null;
  material?: string | null;
  wall_thickness_mm?: number | null;
  angle_deg?: number | null;
};

export type ComponentType = 'pipe' | 'elbow' | 'valve' | 'tee' | 'flange' | 'unknown';

export type Component = {
  id: string;
  type: ComponentType;
  name?: string | null;
  attributes: ComponentAttributes;
  display?: { centroid: Vec3 } | null;
};

export type Connection = {
  a_component_id: string;
  b_component_id: string;
  gap_mm?: number | null;
};

export type PipelineGraph = {
  components: Component[];
  connections: Connection[];
};

export type IngestResponse = {
  source_format: 'step';
  filename: string;
  mesh: Mesh;
  graph: PipelineGraph;
  warnings: string[];
};

export type Severity = 'critical' | 'warning' | 'info';

export type Issue = {
  code: string;
  severity: Severity;
  message: string;
  component_id?: string | null;
  details: Record<string, unknown>;
};

export type Suggestion = {
  message: string;
  component_id?: string | null;
  params: Record<string, unknown>;
};

export type AnalyzeRequest = {
  graph: PipelineGraph;
  hydraulics: {
    flow_rate_lps: number;
    fluid_density_kg_m3?: number;
    fluid_dynamic_viscosity_pa_s?: number;
  };
  tolerances?: {
    elbow_angle_deg?: number;
    endpoint_gap_mm?: number;
  };
};

export type AnalyzeResponse = {
  issues: Issue[];
  suggestions: Suggestion[];
  health_score: number;
};
