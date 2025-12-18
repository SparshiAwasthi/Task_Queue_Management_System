from fastapi import FastAPI
from pydantic import BaseModel
import requests

app = FastAPI()
DJANGO_API = "http://backend:8000"
#DJANGO_API = "http://backend:8000"
class TaskCreate(BaseModel):
    username: str
    name: str
    description: str = ""


class TaskUpdate(BaseModel):
    status: str = None
    description: str = None

@app.post("/create_task/")
def create_task(data: TaskCreate):
    try:
        res = requests.post(f"{DJANGO_API}/tasks/create/", json=data.dict())
        if res.status_code not in [200, 201]:
            return {
                "error": f"Backend returned {res.status_code}",
                "backend_response": res.text
            }
        return res.json()
    except Exception as e:
        return {"error": str(e)}

@app.get("/tasks/")
def list_tasks(status: str = None, username: str = None):
    params = {}
    if status:
        params["status"] = status
    if username:
        params["username"] = username
    try:
        res = requests.get(f"{DJANGO_API}/tasks/", params=params)
        if res.status_code != 200:
            return {
                "error": f"Backend returned {res.status_code}",
                "backend_response": res.text
            }
        return res.json()
    except Exception as e:
        return {"error": str(e)}

@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    try:
        res = requests.get(f"{DJANGO_API}/tasks/{task_id}/")
        if res.status_code == 404:
            return {"error": "Task not found"}
        elif res.status_code != 200:
            return {
                "error": f"Backend returned {res.status_code}",
                "backend_response": res.text
            }
        return res.json()
    except Exception as e:
        return {"error": str(e)}

@app.put("/tasks/{task_id}")
def update_task(task_id: int, data: TaskUpdate):
    try:
        res = requests.put(f"{DJANGO_API}/tasks/{task_id}/update/", json=data.dict())
        if res.status_code == 404:
            return {"error": "Task not found"}
        elif res.status_code not in [200, 202]:
            return {
                "error": f"Backend returned {res.status_code}",
                "backend_response": res.text
            }
        return res.json()
    except Exception as e:
        return {"error": str(e)}

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    try:
        res = requests.delete(f"{DJANGO_API}/tasks/{task_id}/delete/")
        if res.status_code == 404:
            return {"error": "Task not found"}
        elif res.status_code not in [200, 204]:
            return {
                "error": f"Backend returned {res.status_code}",
                "backend_response": res.text
            }
        return {"message": f"Task {task_id} deleted successfully"}
    except Exception as e:
        return {"error": str(e)}
