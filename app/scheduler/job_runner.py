# app/scheduler/job_runner.py

import importlib
import inspect
import asyncio
import logging
from datetime import datetime
from app.utils.email_utils import send_email

from app.database import SessionLocal
from app.models.jobs import Job, JobLog

logger = logging.getLogger(__name__)


async def _maybe_await(result):
    if inspect.isawaitable(result):
        return await result
    return result


def _get_callable_from_string(path: str):
    if ":" in path:
        module_path, func_name = path.split(":", 1)
    else:
        module_path, func_name = path.rsplit(".", 1)

    module = importlib.import_module(module_path)
    return getattr(module, func_name)


async def run_job(job_id: int):
    from app.scheduler.scheduler_engine import scheduler

    started_at = datetime.utcnow()

    with SessionLocal() as db:
        try:
            job: Job = db.query(Job).filter(Job.id == job_id).first()
            if not job:
                logger.error(f"[JOB-{job_id}] Not found")
                return

            logger.info(f"[JOB-{job.id}] Starting '{job.name}'")

            log_entry = JobLog(
                job_id=job.id,
                run_status="running",
                started_at=started_at,
                message="Job started.",
            )
            db.add(log_entry)
            db.flush()

            # Load user function
            try:
                func = _get_callable_from_string(job.function_name)
                logger.info(f"[JOB-{job.id}] Loaded function {job.function_name}")
            except Exception as e:
                msg = f"Failed to import function: {e}"
                logger.exception(f"[JOB-{job.id}] {msg}")

                log_entry.run_status = "failed"
                log_entry.finished_at = datetime.utcnow()
                log_entry.message = msg
                db.commit()
                return

            # Execute user function
            try:
                result = func(job_id=job.id, payload=job.payload)
                result = await _maybe_await(result)

                msg = f"Job completed successfully. Result: {result}"
                log_entry.run_status = "success"
                log_entry.message = msg
                logger.info(f"[JOB-{job.id}] SUCCESS")

            except Exception as exc:
                msg = f"Execution error: {exc}"
                logger.exception(f"[JOB-{job.id}] {msg}")

                log_entry.run_status = "failed"
                log_entry.message = msg

            log_entry.finished_at = datetime.utcnow()
            job.last_run_at = log_entry.finished_at

            aps_job = scheduler.get_job(str(job.id))
            if aps_job and aps_job.next_run_time:
                job.next_run_at = aps_job.next_run_time

            db.commit()

        except Exception:
            db.rollback()
            logger.exception(f"[JOB-{job_id}] Unexpected error")



