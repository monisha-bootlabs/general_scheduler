import logging
from app.scheduler.scheduler_engine import start_scheduler
from app.scheduler.job_loader import load_jobs_from_db

logger = logging.getLogger(__name__)

def start_scheduler_service():
    """
    Called on FastAPI startup.
    Loads all DB jobs and starts APScheduler.
    """
    logger.info("Starting Scheduler Service...")

    # Load all jobs from DB
    load_jobs_from_db()

    # Start APScheduler engine
    start_scheduler()

    logger.info("Scheduler Service started successfully.")
