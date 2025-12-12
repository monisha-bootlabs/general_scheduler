from sqlalchemy import Column, Integer, String, Boolean, JSON, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    job_type = Column(String, nullable=False)              # interval | cron
    schedule = Column(JSON, nullable=False)                # {"seconds": 30} or {"hour": 3}
    function_name = Column(String, nullable=False)         # python function path
    is_active = Column(Boolean, default=True)
    last_run_at = Column(DateTime, nullable=True)
    next_run_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    payload = Column(JSON, nullable=False)

    joblogs = relationship("JobLog", back_populates="job", cascade="all ,delete-orphan")

class JobLog(Base):
    __tablename__ = "job_logs"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    run_status = Column(String)            # success | failed
    started_at = Column(DateTime, server_default=func.now())
    finished_at = Column(DateTime, nullable=True)
    message = Column(Text)

    job = relationship("Job", back_populates="joblogs")