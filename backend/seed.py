from datetime import date

from backend.database import SessionLocal, Base, engine
from backend.models import User, Project, Task


Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    # -------------------------
    # USERS
    # -------------------------

    user1 = db.query(User).filter(
        User.email == "palak@example.com"
    ).first()

    if not user1:
        user1 = User(
            name="Palak",
            email="palak@example.com"
        )
        db.add(user1)

    user2 = db.query(User).filter(
        User.email == "rahul@example.com"
    ).first()

    if not user2:
        user2 = User(
            name="Rahul",
            email="rahul@example.com"
        )
        db.add(user2)

    db.commit()

    db.refresh(user1)
    db.refresh(user2)

    print("Users ready")


    # -------------------------
    # PROJECTS
    # -------------------------

    project1 = db.query(Project).filter(
        Project.name == "Dark Store Operations"
    ).first()

    if not project1:
        project1 = Project(
            name="Dark Store Operations",
            owner_id=user1.id
        )
        db.add(project1)

    project2 = db.query(Project).filter(
        Project.name == "TaskFlow Development"
    ).first()

    if not project2:
        project2 = Project(
            name="TaskFlow Development",
            owner_id=user2.id
        )
        db.add(project2)

    db.commit()

    db.refresh(project1)
    db.refresh(project2)

    print("Projects ready")


    # -------------------------
    # TASKS
    # -------------------------

    task1 = db.query(Task).filter(
        Task.title == "Learn FastAPI"
    ).first()

    if not task1:
        task1 = Task(
            title="Learn FastAPI",
            priority="high",
            due_date=date(2026, 8, 20),
            status="pending",
            project_id=project1.id
        )
        db.add(task1)

    task2 = db.query(Task).filter(
        Task.title == "Learn SQLAlchemy"
    ).first()

    if not task2:
        task2 = Task(
            title="Learn SQLAlchemy",
            priority="medium",
            due_date=date(2026, 8, 21),
            status="pending",
            project_id=project1.id
        )
        db.add(task2)

    task3 = db.query(Task).filter(
        Task.title == "Build frontend"
    ).first()

    if not task3:
        task3 = Task(
            title="Build frontend",
            priority="low",
            due_date=date(2026, 8, 22),
            status="pending",
            project_id=project2.id
        )
        db.add(task3)

    db.commit()

    print("Tasks ready")
    print("Database seeded successfully!")

finally:
    db.close()