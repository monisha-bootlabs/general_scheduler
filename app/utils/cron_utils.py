# # app/scheduler/cron_utils.py
# import logging

# logger = logging.getLogger(__name__)

# async def run_cron_job(job_id: int, payload: dict):
#     """
#     This function will be executed for CRON-based jobs.
#     Add your actual logic here.
#     """
#     logger.info(f"[CRON JOB] Running job_id={job_id} with payload={payload}")

#     # Example logic:
#     # Send email, cleanup files, sync something, etc.
#     return {"status": "success", "job_id": job_id}


import logging
from app.utils.email_utils import send_email

logger = logging.getLogger(__name__)

async def run_cron_job(job_id: int, payload: dict):

    logger.info(f"[CRON JOB] Running job_id={job_id} with payload={payload}")

    # ---------------------------------------------------
    # 1. Extract email inputs from payload
    # ---------------------------------------------------
    recipients = payload.get("recipients", [])
    subject = payload.get("subject", "Scheduled Email Notification")
    body = payload.get("body", f"This is an automated email for job_id={job_id}.")

    if not recipients:
        logger.error(f"[CRON JOB ERROR] job_id={job_id} → No email recipients provided")
        return {"status": "failed", "message": "No recipients provided"}

    # ---------------------------------------------------
    # 2. Send the email
    # ---------------------------------------------------
    result = send_email(subject, body, recipients)

    if result["status"] == "success":
        logger.info(f"[EMAIL SENT] job_id={job_id} → {recipients}")
    else:
        logger.error(f"[EMAIL FAILED] job_id={job_id} → {result['message']}")

    # ---------------------------------------------------
    # 3. Return result to scheduler engine
    # ---------------------------------------------------
    return {
        "status": result["status"],
        "job_id": job_id,
        "message": result.get("message")
    }

