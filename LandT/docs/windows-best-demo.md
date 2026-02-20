# Windows: Best demo setup (STEP mesh + recognition enabled)

This project can run in two modes:
- **Workflow demo** (no OpenCascade): backend returns warnings + synthetic components
- **Best demo** (with OpenCascade): backend tessellates STEP to mesh + runs STEP feature recognition

Below are the exact steps for the **best demo**.

## 0) Install prerequisites

### A) Install Miniforge (recommended)
- Install **Miniforge3 (Windows x86_64)**.
- After install, open **"Miniforge Prompt"**.

Why Miniforge?
- `pythonocc-core` is typically installed from **conda-forge**, not pip.

### B) Node.js
- Install Node.js LTS (needed for the frontend).

## 1) Create the OCC-enabled environment

In **Miniforge Prompt**:

```bat
cd /d C:\Aravinth\aarush
powershell -ExecutionPolicy Bypass -File .\scripts\setup-occt-env.ps1
```

This will:
- Create conda env `aarush-occt`
- Install `pythonocc-core` from conda-forge
- Install backend pip requirements into the same env

## 2) Run backend (OCC enabled)

In **Miniforge Prompt**:

```bat
cd /d C:\Aravinth\aarush
set BACKEND_PORT=8010
powershell -ExecutionPolicy Bypass -File .\scripts\run-backend-occt.ps1
```

Check:
- http://localhost:8000/api/health

## 3) Run frontend

In a normal PowerShell (or same prompt):

```bat
cd /d C:\Aravinth\aarush\frontend
copy .env.example .env
npm install
npm run dev
```

Open:
- http://localhost:5173

## 4) Demo checklist
- Upload a `.step` / `.stp` file
- You should see:
  - Real 3D mesh (if tessellation succeeded)
  - Markers for recognized components (pipes/elbows) (heuristic)
  - Warnings (unit assumptions, etc.)
- Enter flow rate (L/s) → Analyze

## Troubleshooting

### "conda is not recognized"
- You are not in Miniforge Prompt or conda is not initialized.
- Open Miniforge Prompt and retry.

### "Python was not found" / Microsoft Store message
- Install Python via conda (this guide does), or disable Windows Store app execution alias:
  Settings → Apps → Advanced app settings → App execution aliases → turn off `python.exe` aliases.

### STEP loads but mesh is empty
- Some STEP files may fail tessellation.
- Check backend response warnings.
