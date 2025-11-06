import threading
import queue
import uuid
from datetime import datetime
from enum import Enum

class JobStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class JobQueue:
    def __init__(self, num_workers=5):
        self.queue = queue.Queue()
        self.jobs = {}  # {job_id: {status, result, error}}
        self.workers = []
        self.num_workers = num_workers
        self.start_workers()
    
    def start_workers(self):
        for i in range(self.num_workers):
            worker = threading.Thread(target=self._worker, daemon=True)
            worker.start()
            self.workers.append(worker)
    
    def _worker(self):
        while True:
            try:
                job_id, func, args, kwargs = self.queue.get()
                self.jobs[job_id]['status'] = JobStatus.PROCESSING.value
                self.jobs[job_id]['started_at'] = datetime.now().isoformat()
                
                result = func(*args, **kwargs)
                
                self.jobs[job_id]['status'] = JobStatus.COMPLETED.value
                self.jobs[job_id]['result'] = result
                self.jobs[job_id]['completed_at'] = datetime.now().isoformat()
            except Exception as e:
                self.jobs[job_id]['status'] = JobStatus.FAILED.value
                self.jobs[job_id]['error'] = str(e)
            finally:
                self.queue.task_done()
    
    def submit_job(self, func, *args, **kwargs):
        job_id = str(uuid.uuid4())
        self.jobs[job_id] = {
            'status': JobStatus.PENDING.value,
            'created_at': datetime.now().isoformat()
        }
        self.queue.put((job_id, func, args, kwargs))
        return job_id
    
    def get_job_status(self, job_id):
        return self.jobs.get(job_id, None)

job_queue = JobQueue(num_workers=10)