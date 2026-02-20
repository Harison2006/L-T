import type { AnalyzeRequest, AnalyzeResponse, IngestResponse } from './types';

const API_BASE = (import.meta as any).env?.VITE_API_BASE ?? 'http://localhost:8000/api';

export async function ingestStep(file: File): Promise<IngestResponse> {
  const form = new FormData();
  form.append('file', file);

  const res = await fetch(`${API_BASE}/ingest/step`, {
    method: 'POST',
    body: form,
  });

  if (!res.ok) {
    const text = await res.text();
    throw new Error(`Ingest failed (${res.status}): ${text}`);
  }

  return (await res.json()) as IngestResponse;
}

export async function analyze(req: AnalyzeRequest): Promise<AnalyzeResponse> {
  const res = await fetch(`${API_BASE}/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(req),
  });

  if (!res.ok) {
    const text = await res.text();
    throw new Error(`Analyze failed (${res.status}): ${text}`);
  }

  return (await res.json()) as AnalyzeResponse;
}
