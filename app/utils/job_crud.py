from sqlalchemy.orm import Session
from app.models.jobs import Job, JobLog

def create_job(db: Session, data: dict):
    allowed = {c.name for c in Job.__table__.columns}
    filtered = {k: v for k, v in data.items() if k in allowed}
    job = Job(**filtered)
    db.add(job)
    db.commit()
    db.refresh(job)
    return job

def get_jobs(db: Session):
    return db.query(Job).all()

def get_job(db: Session, job_id: int):
    return db.query(Job).filter(Job.id == job_id).first()

def update_job(db: Session, job_id: int, data: dict):
    job = get_job(db, job_id)
    if not job:
        return None
    for key, value in data.items():
        setattr(job, key, value)
    db.commit()
    db.refresh(job)
    return job

def delete_job(db: Session, job_id: int):
    job = get_job(db, job_id)
    if not job:
        return False
    db.delete(job)
    db.commit()
    return True

def create_log(db: Session, job_id: int, status: str, message: str):
    log = JobLog(job_id=job_id, run_status=status, message=message)
    db.add(log)
    db.commit()
    return log
