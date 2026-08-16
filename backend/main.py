import time

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import func
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .models import User, Project, Task
from .schemas import (
    UserCreate,
    UserResponse,
    ProjectCreate,
    ProjectResponse,
    TaskCreate,
    TaskUpdate,
    TaskResponse,
    QuickAddRequest
)

from .algorithms import (
    insertion_sort,
    binary_search,
    linear_search
)

from .quick_add import parse_task


Base.metadata.create_all(bind=engine)

app = FastAPI(title="TaskFlow API")


# -------------------------
# CORS
# -------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ],
    allow_credentials=True,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "DELETE"
    ],
    allow_headers=[
        "Content-Type"
    ]
)


# -------------------------
# Request logging middleware
# -------------------------

@app.middleware("http")
async def log_requests(request, call_next):

    start = time.time()

    response = await call_next(request)

    elapsed = (time.time() - start) * 1000

    print(
        f"{request.method} "
        f"{request.url.path} "
        f"{elapsed:.2f} ms"
    )

    return response


@app.post(
    "/users",
    response_model=UserResponse,
    status_code=201
)
def create_user(
    user: UserCreate,
    db: Session = Depends(get_db)
):

    existing = db.query(User).filter(
        User.email == user.email
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    new_user = User(
        name=user.name,
        email=user.email
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@app.get(
    "/users",
    response_model=list[UserResponse]
)
def list_users(
    db: Session = Depends(get_db)
):

    return db.query(User).all()

@app.post(
    "/projects",
    response_model=ProjectResponse,
    status_code=201
)
def create_project(
    project: ProjectCreate,
    db: Session = Depends(get_db)
):

    owner = db.query(User).filter(
        User.id == project.owner_id
    ).first()

    if not owner:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    new_project = Project(
        name=project.name,
        owner_id=project.owner_id
    )

    db.add(new_project)
    db.commit()
    db.refresh(new_project)

    return new_project


@app.get(
    "/projects",
    response_model=list[ProjectResponse]
)
def list_projects(
    db: Session = Depends(get_db)
):

    return db.query(Project).all()


@app.post(
    "/tasks",
    response_model=TaskResponse,
    status_code=201
)
def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db)
):

    project = db.query(Project).filter(
        Project.id == task.project_id
    ).first()

    if not project:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    new_task = Task(
        title=task.title,
        priority=task.priority,
        due_date=task.due_date,
        status=task.status,
        project_id=task.project_id
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task


@app.get(
    "/tasks",
    response_model=list[TaskResponse]
)
def list_tasks(
    sort: str | None = None,
    db: Session = Depends(get_db)
):

    tasks = db.query(Task).all()

    records = [
        {
            "id": task.id,
            "title": task.title,
            "priority": task.priority,
            "due_date": task.due_date,
            "status": task.status,
            "project_id": task.project_id
        }
        for task in tasks
    ]

    if sort == "priority":

        priority_rank = {
            "low": 1,
            "medium": 2,
            "high": 3
        }

        for record in records:
            record["priority_rank"] = priority_rank[
                record["priority"]
            ]

        insertion_sort(
            records,
            "priority_rank"
        )

        for record in records:
            del record["priority_rank"]

    return records


@app.get(
    "/tasks/{task_id}",
    response_model=TaskResponse
)
def get_task(
    task_id: int,
    db: Session = Depends(get_db)
):

    task = db.query(Task).filter(
        Task.id == task_id
    ).first()

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return task



@app.put(
    "/tasks/{task_id}",
    response_model=TaskResponse
)
def update_task(
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db)
):

    task = db.query(Task).filter(
        Task.id == task_id
    ).first()

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    task.title = task_data.title
    task.priority = task_data.priority
    task.due_date = task_data.due_date
    task.status = task_data.status

    db.commit()
    db.refresh(task)

    return task

@app.delete("/tasks/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db)
):

    task = db.query(Task).filter(
        Task.id == task_id
    ).first()

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    db.delete(task)
    db.commit()

    return {
        "message": "Task deleted successfully"
    }


@app.get("/tasks/search")
def search_tasks(
    title: str,
    algo: str = "binary",
    db: Session = Depends(get_db)
):

    tasks = db.query(Task).all()

    records = [
        {
            "id": task.id,
            "title": task.title
        }
        for task in tasks
    ]

    if algo == "binary":

        insertion_sort(records, "title")

        index = binary_search(
            records,
            title,
            "title"
        )

    elif algo == "linear":

        index = linear_search(
            records,
            title,
            "title"
        )

    else:
        raise HTTPException(
            status_code=400,
            detail="Algorithm must be binary or linear"
        )

    if index == -1:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    task_id = records[index]["id"]

    task = db.query(Task).filter(
        Task.id == task_id
    ).first()

    return task

@app.get("/projects/statistics")
def project_statistics(
    db: Session = Depends(get_db)
):

    results = (
        db.query(
            Project.id,
            Project.name,
            func.count(Task.id).label("task_count")
        )
        .outerjoin(Task)
        .group_by(Project.id)
        .all()
    )

    return [
        {
            "project_id": row.id,
            "project_name": row.name,
            "task_count": row.task_count
        }
        for row in results
    ]

@app.post(
    "/tasks/quick-add",
    response_model=TaskResponse,
    status_code=201
)
def quick_add(
    data: QuickAddRequest,
    db: Session = Depends(get_db)
):

    project = db.query(Project).filter(
        Project.id == data.project_id
    ).first()

    if not project:
        raise HTTPException(
            status_code=422,
            detail="Project does not exist"
        )

    parsed = parse_task(data.description)

    new_task = Task(
        title=parsed["title"],
        priority=parsed["priority"],
        due_date=parsed["due_date_hint"],
        project_id=data.project_id,
        status="pending"
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task