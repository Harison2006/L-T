from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.ingest import router as ingest_router
from app.routers.analysis import router as analysis_router

app = FastAPI(title="3D Pipeline Analysis Prototype", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"] ,
    allow_headers=["*"],
)

app.include_router(ingest_router, prefix="/api")
app.include_router(analysis_router, prefix="/api")


@app.get("/api/health")
def health():
    return {"ok": True}
