# src/worker.py

import threading
import uuid
from typing import Any, Dict

# Thread-safe global job store
JOBS: Dict[str, Dict[str, Any]] = {}
JOBS_LOCK = threading.Lock()


def create_job(payload: Dict[str, Any]) -> str:
    """Create a new job and return its job_id."""
    job_id = str(uuid.uuid4())
    job = {
        "status": "queued",
        "progress": 0,
        "result": None,
        "error": None,
        "message": None,
        "payload": payload,
    }
    with JOBS_LOCK:
        JOBS[job_id] = job
    return job_id


def get_job(job_id: str) -> Dict[str, Any] | None:
    """Return a job from the store by ID."""
    with JOBS_LOCK:
        return JOBS.get(job_id)


def update_job_progress(job_id: str, progress: int, message: str | None = None) -> None:
    """Update job progress and optional status message."""
    with JOBS_LOCK:
        if job_id in JOBS:
            JOBS[job_id]["progress"] = int(progress)
            if message is not None:
                JOBS[job_id]["message"] = message


def set_job_result(job_id: str, result: Any) -> None:
    """Mark the job as complete and store result."""
    with JOBS_LOCK:
        if job_id in JOBS:
            JOBS[job_id]["status"] = "done"
            JOBS[job_id]["result"] = result
            JOBS[job_id]["progress"] = 100


def set_job_error(job_id: str, error: str) -> None:
    """Mark job as error and store error message."""
    with JOBS_LOCK:
        if job_id in JOBS:
            JOBS[job_id]["status"] = "error"
            JOBS[job_id]["error"] = error
            JOBS[job_id]["progress"] = 100


def run_job_async(job_id: str, func, *args, **kwargs) -> None:
    """Run a job in a background thread."""

    def _target():
        try:
            update_job_progress(job_id, 1, "started")
            func(job_id, *args, **kwargs)
        except Exception as e:
            set_job_error(job_id, str(e))

    t = threading.Thread(target=_target, daemon=True)
    t.start()
