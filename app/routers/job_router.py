from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.database import get_db
from app.models.jobs import Job
from app.schemas.job_schema import JobCreate, JobUpdate, JobResponse
from app.scheduler.job_loader import (
    handle_job_create_or_update,
    handle_job_delete,
)

import logging

logger = logging.getLogger(__name__)


router = APIRouter(tags=["Jobs"])


@router.post("/", response_model=JobResponse)
def create_job_api(payloadR: JobCreate, db: Session = Depends(get_db)):
    try:
        job = Job(
            name=payloadR.name,
            job_type=payloadR.job_type,
            schedule=payloadR.schedule,
            function_name=payloadR.function_name,
            is_active=payloadR.is_active,
            payload=payloadR.payload
        )
        db.add(job)
        db.commit()
        db.refresh(job)

    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

    # Sync scheduler AFTER DB save
    try:
        handle_job_create_or_update(job.id)
    except Exception as e:
        print(f"[Scheduler Sync Failed] {e}")

        # Return failure to client (job remains in DB)
        raise HTTPException(
            status_code=500,
            detail="Job created in database, but scheduler failed to sync.",
        )

    return job



@router.get("/", response_model=list[JobResponse])
def list_jobs_api(db: Session = Depends(get_db)):
    return db.query(Job).all()


@router.get("/{job_id}", response_model=JobResponse)
def get_job_api(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job



@router.patch("/{job_id}", response_model=JobResponse)
def update_job_api(job_id: int, payload: JobUpdate, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    try:
        # Apply updated fields
        for key, value in payload.dict(exclude_unset=True).items():
            setattr(job, key, value)

        db.commit()
        db.refresh(job)

    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    try:
        handle_job_create_or_update(job.id)

    except Exception as e:
        logger.error(f"[Scheduler Sync Failed] Job ID {job.id}: {e}")
        # NOTE: DB update is already committed — this error informs the client
        raise HTTPException(
            status_code=500,
            detail="Job updated in database, but scheduler failed to sync."
        )

    return job



@router.delete("/{job_id}")
def delete_job_api(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    try:
        db.delete(job)
        db.commit()

    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

    try:
        handle_job_delete(job_id)

    except Exception as e:
        logger.error(f"[Scheduler Delete Sync Failed] Job ID {job_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail="Job deleted in database, but scheduler failed to remove job."
        )

    return {"message": "Job deleted successfully"}
