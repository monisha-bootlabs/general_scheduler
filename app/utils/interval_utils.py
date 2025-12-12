# app/scheduler/interval_utils.py
import logging

logger = logging.getLogger(__name__)

async def run_interval_job(job_id: int, payload: dict):
    """
    This function will be executed for INTERVAL-based jobs.
    Add your actual logic here.
    """
    logger.info(f"[INTERVAL JOB] Running job_id={job_id} with payload={payload}")

    # Example logic:
    # Poll APIs, send reminder, refresh data, etc.
    return {"status": "success", "job_id": job_id}
