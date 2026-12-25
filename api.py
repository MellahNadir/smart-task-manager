from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from db import get_connection
from manager import TaskManager

app = FastAPI(title="Smart Task Manager")
manager = TaskManager()


class TaskCreate(BaseModel):
    title: str
    category: str
    priority: str
    due_date: str


class TaskUpdate(BaseModel):
    title: str | None = None
    category: str | None = None
    priority: str | None = None
    due_date: str | None = None
    is_completed: bool | None = None


@app.get("/health/db")
def health_db():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1;")
            cur.fetchone()
    return {"status": "ok", "table": "tasks_v2"}


@app.post("/tasks", status_code=201)
def create_task(payload: TaskCreate):
    task = manager.add_task(
        payload.title,
        payload.category,
        payload.priority,
        payload.due_date,
    )
    return task.to_dict()


@app.get("/tasks")
def list_tasks(
    category: str | None = Query(default=None),
    priority: str | None = Query(default=None),
    is_completed: bool | None = Query(default=None),
    search: str | None = Query(default=None),
):
    if any(v is not None for v in (category, priority, is_completed, search)):
        tasks = manager.filter_tasks(
            category=category,
            priority=priority,
            is_completed=is_completed,
            search=search,
        )
    else:
        tasks = manager.get_all_tasks()
    return [task.to_dict() for task in tasks]


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    task = manager.get_task_by_id(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task.to_dict()


@app.patch("/tasks/{task_id}")
def patch_task(task_id: int, payload: TaskUpdate):
    task = manager.update_task(
        task_id,
        title=payload.title,
        category=payload.category,
        priority=payload.priority,
        due_date=payload.due_date,
        is_completed=payload.is_completed,
    )
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task.to_dict()


@app.patch("/tasks/{task_id}/complete")
def complete_task(task_id: int):
    updated = manager.complete_task(task_id)
    if not updated:
        raise HTTPException(status_code=404, detail="Task not found")
    task = manager.get_task_by_id(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task.to_dict()


@app.delete("/tasks/{task_id}")
def remove_task(task_id: int):
    deleted = manager.delete_task(task_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"deleted": True, "task_id": task_id}