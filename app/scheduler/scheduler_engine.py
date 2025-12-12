# app/scheduler/scheduler_engine.py
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger

logger = logging.getLogger(__name__)
scheduler = AsyncIOScheduler()


def start_scheduler():
    if not scheduler.running:
        scheduler.start()
        logger.info("APScheduler started")


def shutdown_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("APScheduler stopped")


def add_interval_job(func, seconds: int, job_id: str, kwargs: dict = None):
    scheduler.add_job(
        func,
        trigger=IntervalTrigger(seconds=seconds),
        id=job_id,
        kwargs=kwargs,
        replace_existing=True,
    )
    logger.info(f"Scheduled INTERVAL job {job_id} -> every {seconds}s")



def add_cron_job(func, cron_kwargs: dict, job_id: str, kwargs: dict = None):
    scheduler.add_job(
        func,
        trigger=CronTrigger(**cron_kwargs),
        id=job_id,
        kwargs=kwargs,
        replace_existing=True,
    )
    logger.info(f"Scheduled CRON job {job_id} -> {cron_kwargs}")


def remove_job(job_id: str):
    try:
        scheduler.remove_job(job_id)
        logger.info(f"Removed job {job_id} from APScheduler")
    except Exception:
        pass


def get_all_scheduled_job_ids():
    return {job.id for job in scheduler.get_jobs()}
