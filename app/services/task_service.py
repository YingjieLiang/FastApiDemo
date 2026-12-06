from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskStatus, TaskUpdate


def list_tasks(
    db: Session,
    *,
    status: TaskStatus | None = None,
    keyword: str | None = None,
    skip: int = 0,
    limit: int = 20,
) -> tuple[list[Task], int]:
    """Query tasks with optional status filter, keyword search, and pagination."""
    stmt = select(Task)

    if status is not None:
        stmt = stmt.where(Task.status == status.value)

    if keyword:
        pattern = f"%{keyword.strip()}%"
        stmt = stmt.where(
            or_(
                Task.title.ilike(pattern),
                Task.description.ilike(pattern),
            )
        )

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = db.scalar(count_stmt) or 0

    items = list(
        db.scalars(
            stmt.order_by(Task.priority.asc(), Task.id.desc()).offset(skip).limit(limit)
        ).all()
    )
    return items, total


def get_task_or_404(db: Session, task_id: int) -> Task:
    """Fetch a single task by ID or raise NotFoundError."""
    task = db.get(Task, task_id)
    if task is None:
        raise NotFoundError(message=f"Task {task_id} not found", code="task_not_found")
    return task


def create_task(db: Session, payload: TaskCreate) -> Task:
    """Create and persist a new task."""
    task = Task(
        title=payload.title,
        description=payload.description,
        status=payload.status.value,
        priority=payload.priority,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def update_task(db: Session, task_id: int, payload: TaskUpdate) -> Task:
    """Partially update an existing task using only provided fields."""
    task = get_task_or_404(db, task_id)
    updates = payload.model_dump(exclude_unset=True)

    for field, value in updates.items():
        if field == "status" and isinstance(value, TaskStatus):
            setattr(task, field, value.value)
        else:
            setattr(task, field, value)

    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task_id: int) -> None:
    """Delete an existing task by ID."""
    task = get_task_or_404(db, task_id)
    db.delete(task)
    db.commit()
