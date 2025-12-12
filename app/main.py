# app/main.py

from fastapi import FastAPI
from app.routers.job_router import router as job_router

# scheduler imports
from app.scheduler.scheduler_service import start_scheduler_service
from app.scheduler.scheduler_engine import shutdown_scheduler

app = FastAPI()

# Routers
app.include_router(job_router)

@app.on_event("startup")
async def on_startup():
    start_scheduler_service()

@app.on_event("shutdown")
async def on_shutdown():
    shutdown_scheduler()
