from fastapi import APIRouter, Query, status

from app.api.deps import DBSession
from app.schemas.task import TaskCreate, TaskListResponse, TaskRead, TaskStatus, TaskUpdate
from app.services import task_service

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.get("", response_model=TaskListResponse, summary="查询任务列表")
def list_tasks(
    db: DBSession,
    status_filter: TaskStatus | None = Query(default=None, alias="status", description="按状态筛选"),
    q: str | None = Query(default=None, description="按标题或描述模糊搜索"),
    skip: int = Query(default=0, ge=0, description="分页偏移量"),
    limit: int = Query(default=20, ge=1, le=100, description="每页返回条数"),
) -> TaskListResponse:
    """List tasks with optional filtering, keyword search, and pagination."""
    items, total = task_service.list_tasks(
        db,
        status=status_filter,
        keyword=q,
        skip=skip,
        limit=limit,
    )
    return TaskListResponse(
        items=[TaskRead.model_validate(item) for item in items],
        total=total,
        skip=skip,
        limit=limit,
    )


@router.post(
    "",
    response_model=TaskRead,
    status_code=status.HTTP_201_CREATED,
    summary="创建任务",
)
def create_task(payload: TaskCreate, db: DBSession) -> TaskRead:
    """Create a new task."""
    task = task_service.create_task(db, payload)
    return TaskRead.model_validate(task)


@router.get("/{task_id}", response_model=TaskRead, summary="获取单个任务")
def get_task(task_id: int, db: DBSession) -> TaskRead:
    """Fetch a task by ID."""
    task = task_service.get_task_or_404(db, task_id)
    return TaskRead.model_validate(task)


@router.patch("/{task_id}", response_model=TaskRead, summary="局部更新任务")
def update_task(task_id: int, payload: TaskUpdate, db: DBSession) -> TaskRead:
    """Partially update an existing task."""
    task = task_service.update_task(db, task_id, payload)
    return TaskRead.model_validate(task)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="删除任务",
)
def delete_task(task_id: int, db: DBSession) -> None:
    """Delete a task by ID."""
    task_service.delete_task(db, task_id)
