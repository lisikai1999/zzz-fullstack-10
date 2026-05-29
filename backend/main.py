from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from .database import init_db
from .routers import alignment, msa, orf

app = FastAPI(
    title="BioLab Tools",
    description="生物信息学实验室内部分析工具",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(alignment.router)
app.include_router(msa.router)
app.include_router(orf.router)


@app.on_event("startup")
def startup():
    init_db()


@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "BioLab Tools is running"}
