from celery import shared_task
from .models import Task
import time, random

@shared_task
def process_task(task_id):
    try:
        task = Task.objects.get(id=task_id)
        task.status = "IN_PROGRESS"
        task.save()

        time.sleep(random.randint(3, 7))
        task.result = f"Task {task.id} finished successfully with random value {random.randint(1, 100)}"
        task.status = "COMPLETED"
        task.save()

    except Exception as e:
        task.status = "FAILED"
        task.result = str(e)
        task.save()
