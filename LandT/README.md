# 3D Pipeline Analysis & Optimization (Prototype)

This repo is an MVP scaffold for an **industrial piping** validation tool with:
- STEP ingestion (backend)
- Dual-view UI (Three.js viewer + metadata panel)
- Basic geometry/connectivity checks (backend)
- Extensible suggestion & reporting pipeline

## Quick start

### Backend (FastAPI)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend (React + Three.js)
```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## Best demo (recommended)

For real STEP mesh rendering + STEP feature recognition (pipes/elbows), follow:
- [docs/windows-best-demo.md](docs/windows-best-demo.md)

If port 8000 is blocked on your machine, run backend with `BACKEND_PORT=8010` and set frontend `VITE_API_BASE=http://localhost:8010/api`.

## Notes
- STEP parsing/tessellation is **optional** and depends on OpenCascade bindings. See `backend/app/step_importer.py` and docs.
- API contracts and JSON schemas: `docs/api-contracts.md`
- Sprint-1 checklist: `docs/sprint-1.md`
