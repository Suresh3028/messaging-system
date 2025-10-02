from fastapi import FastAPI, HTTPException, Query
from tasks import send_email_task, log_time_sync, log_time_task_async
from tasks import log_time_task_async, send_email_task
import logging

app = FastAPI(title="Messaging System API")

# Setup for the synchronous logging
# We're reusing the logger configured in tasks.py for simplicity
logger = logging.getLogger(__name__)

@app.get("/action")
async def handle_action(
    sendmail: str = Query(None, description="Email address to send a test email to."),
    talktome: bool = Query(False, description="Set to true to log the current time.")
):
    """
    Handles two actions: sending an email asynchronously or logging the current time synchronously.
    """
    if sendmail:
        # --- Email Sending (Asynchronous) ---
        # The .delay() method puts the task on the queue for a Celery worker to pick up.
        task = send_email_task.delay(sendmail)
        logger.info(f"Email task scheduled for {sendmail}. Task ID: {task.id}")
        return {
            "status": "success",
            "message": f"Email sending task queued for {sendmail}.",
            "task_id": task.id,
            "action_type": "async_email"
        }
    

    elif talktome:
        # --- Time Logging (Synchronous) ---
        # This function runs immediately within the web application process (Gunicorn/Uvicorn).
        message = log_time_sync()
        return {
            "status": "success",
            "message": "Time logged synchronously to app.log.",
            "log_entry": message,
            "action_type": "sync_log"
        }
    
    else:
        # Example of how you could make the log task asynchronous if needed
        # task = log_time_task_async.delay()
        # return {"status": "info", "message": "Asynchronous log task queued.", "task_id": task.id}
        
        raise HTTPException(
            status_code=400,
            detail="Invalid action. Use either '?sendmail=<email>' or '?talktome=true'."
        )

# Health Check (Always good practice)
@app.get("/health")
def health_check():
    return {"status": "ok", "app": "FastAPI"}

# The part in quotes is the exact URL you need
@app.post("/THIS_IS_THE_URL/")
def function_name():
    # ... code that calls the task.delay() method ...
    pass

@app.post("/queue-log")
def queue_log_task():
    # This line queues the task to Celery
    task = log_time_task_async.delay()
    return {"message": "Log task queued!", "task_id": task.id}
@app.get("/")
def read_root():
    return {"Hello": "World"}