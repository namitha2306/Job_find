from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import contextlib

from db.database import engine, Base
from api import jobs

@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize DB tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Cleanup if needed

app = FastAPI(
    title="JobHunter AI API",
    description="Backend API for the AI-powered job automation platform",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to the frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(jobs.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to JobHunter AI API. The engine is running."}
