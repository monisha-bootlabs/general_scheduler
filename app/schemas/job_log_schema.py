# app/schemas/job_log_schema.py
from typing import Optional
from datetime import datetime
from pydantic import BaseModel

class JobLogBase(BaseModel):
    run_status: str
    message: Optional[str] = None


class JobLogCreate(JobLogBase):
    job_id: int
    started_at: datetime
    finished_at: Optional[datetime] = None


class JobLogResponse(JobLogBase):
    id: int
    job_id: int
    started_at: datetime
    finished_at: Optional[datetime]

    class Config:
        orm_mode = True
