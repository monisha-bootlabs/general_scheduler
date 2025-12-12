# app/scheduler/job_loader.py
import logging
from app.database import SessionLocal
from app.models.jobs import Job
from app.scheduler.scheduler_engine import (
    add_interval_job,
    add_cron_job,
    remove_job,
    get_all_scheduled_job_ids,
)
from app.scheduler.job_runner import run_job

logger = logging.getLogger(__name__)


def _register_job_in_scheduler(job: Job):

    scheduler_job_id = str(job.id)

    # Remove if exists
    if scheduler_job_id in get_all_scheduled_job_ids():
        remove_job(scheduler_job_id)

    if not job.is_active:
        logger.info(f"Skipping inactive job {job.id}")
        return

    # INTERVAL JOB
    if job.job_type.lower() == "interval":
        seconds = job.schedule.get("seconds")
        if not seconds:
            logger.warning(f"Interval job {job.id} missing seconds")
            return

        add_interval_job(
            func=run_job,
            seconds=int(seconds),
            job_id=scheduler_job_id,
            kwargs={"job_id": job.id},
        )

        logger.info(f"Registered INTERVAL job {job.id}")

    # CRON JOB
    elif job.job_type.lower() == "cron":
        cron_kwargs = job.schedule

        add_cron_job(
            func=run_job,
            cron_kwargs=cron_kwargs,
            job_id=scheduler_job_id,
            kwargs={"job_id": job.id},
        )

        logger.info(f"Registered CRON job {job.id}")

    else:
        logger.warning(f"Unknown job_type for {job.id}")


def load_jobs_from_db():
    db = SessionLocal()
    try:
        jobs = db.query(Job).filter(Job.is_active == True).all()
        logger.info(f"Loading {len(jobs)} active jobs from DB")

        for job in jobs:
            _register_job_in_scheduler(job)

    except Exception:
        logger.exception("Failed to load jobs from DB")

    finally:
        db.close()


def handle_job_create_or_update(job_id: int):
    db = SessionLocal()
    try:
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            logger.error(f"Job {job_id} not found")
            return

        scheduler_job_id = str(job.id)
        remove_job(scheduler_job_id)

        if not job.is_active:
            return

        if job.job_type == "interval":
            seconds = job.schedule.get("seconds")
            add_interval_job(
                func=run_job,
                seconds=int(seconds),
                job_id=scheduler_job_id,
                kwargs={"job_id": job.id},
            )

        elif job.job_type == "cron":
            cron_kwargs = job.schedule
            add_cron_job(
                func=run_job,
                cron_kwargs=cron_kwargs,
                job_id=scheduler_job_id,
                kwargs={"job_id": job.id},
            )

        logger.info(f"Scheduler synced for job {job_id}")

    finally:
        db.close()


def handle_job_delete(job_id: int):
    scheduler_job_id = str(job_id)
    remove_job(scheduler_job_id)
    logger.info(f"Deleted scheduler job {job_id}")
