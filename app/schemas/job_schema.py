# app/schemas/job_schema.py
from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field

class JobBase(BaseModel):
    name: str
    job_type: str                 # interval | cron
    function_name: str
    schedule: Dict[str, Any]      # NOT Optional because DB requires it
    is_active: bool = True
    payload: Optional[Dict[str, Any]] = None

class JobCreate(JobBase):
    pass


class JobUpdate(BaseModel):
    name: Optional[str] = None
    job_type: Optional[str] = None
    function_name: Optional[str] = None
    schedule: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None
    payload: Optional[Dict[str, Any]] = None


class JobResponse(JobBase):
    id: int
    last_run_at: Optional[datetime] = None
    next_run_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        orm_mode = True
