import sqlite3
from contextlib import closing
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


DB_PATH = Path(__file__).with_name("tasks.db")
app = FastAPI(title="Task Management API")


class TaskInput(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    done: bool = False


def connect():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize():
    with closing(connect()) as db:
        with db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS tasks ("
                "id INTEGER PRIMARY KEY, title TEXT NOT NULL, "
                "done INTEGER NOT NULL DEFAULT 0)"
            )


initialize()


@app.get("/tasks")
def list_tasks():
    with closing(connect()) as db:
        rows = db.execute(
            "SELECT id, title, done FROM tasks ORDER BY id"
        ).fetchall()
    return [dict(id=row["id"], title=row["title"], done=bool(row["done"]))
            for row in rows]


@app.post("/tasks", status_code=201)
def create_task(task: TaskInput):
    with closing(connect()) as db:
        with db:
            cursor = db.execute(
                "INSERT INTO tasks(title, done) VALUES (?, ?)",
                (task.title, int(task.done)),
            )
            task_id = cursor.lastrowid
    return {"id": task_id, **task.model_dump()}


@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: TaskInput):
    with closing(connect()) as db:
        with db:
            cursor = db.execute(
                "UPDATE tasks SET title = ?, done = ? WHERE id = ?",
                (task.title, int(task.done), task_id),
            )
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Task not found")
    return {"id": task_id, **task.model_dump()}


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    with closing(connect()) as db:
        with db:
            cursor = db.execute(
                "DELETE FROM tasks WHERE id = ?", (task_id,)
            )
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Task not found")
    return {"deleted": task_id}
