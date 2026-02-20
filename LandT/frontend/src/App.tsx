import './App.css'
import { useMemo, useState } from 'react'
import { analyze, ingestStep } from './api'
import { ThreeViewer } from './ThreeViewer'
import type { AnalyzeResponse, Component, IngestResponse } from './types'

function App() {
  const [ingestRes, setIngestRes] = useState<IngestResponse | null>(null)
  const [selectedComponentId, setSelectedComponentId] = useState<string | null>(null)
  const [flowRateLps, setFlowRateLps] = useState<number>(18)
  const [analysisRes, setAnalysisRes] = useState<AnalyzeResponse | null>(null)

  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const components = ingestRes?.graph.components ?? []
  const selected: Component | null = useMemo(() => {
    if (!selectedComponentId) return null
    return components.find((c) => c.id === selectedComponentId) ?? null
  }, [components, selectedComponentId])

  const onUpload = async (file: File) => {
    setBusy(true)
    setError(null)
    setAnalysisRes(null)
    setSelectedComponentId(null)
    try {
      const res = await ingestStep(file)
      setIngestRes(res)
    } catch (e) {
      setIngestRes(null)
      setError(e instanceof Error ? e.message : String(e))
    } finally {
      setBusy(false)
    }
  }

  const onAnalyze = async () => {
    if (!ingestRes) return
    setBusy(true)
    setError(null)
    try {
      const res = await analyze({
        graph: ingestRes.graph,
        hydraulics: { flow_rate_lps: flowRateLps },
      })
      setAnalysisRes(res)
    } catch (e) {
      setAnalysisRes(null)
      setError(e instanceof Error ? e.message : String(e))
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="app">
      <header className="topbar">
        <div className="title">3D Pipeline Analysis (Prototype)</div>
        <div className="spacer" />
        <div className="hint">STEP • Industrial piping • Flow rate input (L/s)</div>
      </header>

      <div className="content">
        <div className="leftPane">
          <ThreeViewer
            mesh={ingestRes?.mesh ?? null}
            components={components}
            selectedComponentId={selectedComponentId}
            onSelect={setSelectedComponentId}
          />
        </div>

        <aside className="rightPane">
          <section className="panelSection">
            <div className="sectionTitle">Input</div>
            <input
              type="file"
              accept=".step,.stp"
              disabled={busy}
              onChange={(e) => {
                const f = e.target.files?.[0]
                if (f) void onUpload(f)
              }}
            />

            <div className="row">
              <label className="label">Flow rate (L/s)</label>
              <input
                className="number"
                type="number"
                min={0}
                step={0.1}
                value={flowRateLps}
                disabled={busy}
                onChange={(e) => setFlowRateLps(Number(e.target.value))}
              />
              <button disabled={busy || !ingestRes} onClick={() => void onAnalyze()}>
                Analyze
              </button>
            </div>

            {ingestRes?.filename ? <div className="meta">File: {ingestRes.filename}</div> : null}
            {ingestRes?.warnings?.length ? (
              <div className="warnings">
                {ingestRes.warnings.map((w, i) => (
                  <div key={i} className="warningItem">
                    {w}
                  </div>
                ))}
              </div>
            ) : null}

            {error ? <div className="error">{error}</div> : null}
          </section>

          <section className="panelSection">
            <div className="sectionTitle">Selected Component</div>
            {selected ? (
              <div className="kv">
                <div className="kvRow">
                  <div className="k">ID</div>
                  <div className="v">{selected.id}</div>
                </div>
                <div className="kvRow">
                  <div className="k">Type</div>
                  <div className="v">{selected.type}</div>
                </div>
                {selected.name ? (
                  <div className="kvRow">
                    <div className="k">Name</div>
                    <div className="v">{selected.name}</div>
                  </div>
                ) : null}
                {selected.attributes?.material ? (
                  <div className="kvRow">
                    <div className="k">Material</div>
                    <div className="v">{selected.attributes.material}</div>
                  </div>
                ) : null}
                {selected.attributes?.diameter_mm != null ? (
                  <div className="kvRow">
                    <div className="k">Diameter</div>
                    <div className="v">{selected.attributes.diameter_mm} mm</div>
                  </div>
                ) : null}
                {selected.attributes?.wall_thickness_mm != null ? (
                  <div className="kvRow">
                    <div className="k">Wall</div>
                    <div className="v">{selected.attributes.wall_thickness_mm} mm</div>
                  </div>
                ) : null}
                {selected.attributes?.angle_deg != null ? (
                  <div className="kvRow">
                    <div className="k">Angle</div>
                    <div className="v">{selected.attributes.angle_deg}°</div>
                  </div>
                ) : null}
              </div>
            ) : (
              <div className="muted">Click a marker in the 3D view.</div>
            )}
          </section>

          <section className="panelSection">
            <div className="sectionTitle">Analysis</div>
            {analysisRes ? (
              <>
                <div className="meta">Health score: {analysisRes.health_score}%</div>
                <div className="list">
                  {analysisRes.issues.length ? (
                    analysisRes.issues.map((it) => (
                      <div key={it.code + (it.component_id ?? '')} className={`issue ${it.severity}`}>
                        <div className="issueTitle">
                          {it.severity.toUpperCase()}: {it.code}
                        </div>
                        <div className="issueMsg">{it.message}</div>
                      </div>
                    ))
                  ) : (
                    <div className="muted">No issues reported.</div>
                  )}
                </div>

                <div className="sectionTitle">Suggestions</div>
                <div className="list">
                  {analysisRes.suggestions.length ? (
                    analysisRes.suggestions.map((s, i) => (
                      <div key={i} className="suggestion">
                        {s.message}
                      </div>
                    ))
                  ) : (
                    <div className="muted">No suggestions.</div>
                  )}
                </div>
              </>
            ) : (
              <div className="muted">Upload a STEP file and click Analyze.</div>
            )}
          </section>
        </aside>
      </div>
    </div>
  )
}

export default App
