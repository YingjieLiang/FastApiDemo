from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class TaskStatus(str, Enum):
    """Allowed lifecycle states for a task."""

    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class TaskBase(BaseModel):
    """Shared validation fields for task payloads."""

    title: str = Field(..., min_length=1, max_length=120, description="任务标题")
    description: str | None = Field(default=None, max_length=1000, description="任务描述")
    priority: int = Field(default=3, ge=1, le=5, description="优先级（1 最高，5 最低）")


class TaskCreate(TaskBase):
    """Request payload for creating a task."""

    status: TaskStatus = Field(default=TaskStatus.TODO, description="任务状态")


class TaskUpdate(BaseModel):
    """Request payload for partially updating a task."""

    title: str | None = Field(default=None, min_length=1, max_length=120, description="任务标题")
    description: str | None = Field(default=None, max_length=1000, description="任务描述")
    status: TaskStatus | None = Field(default=None, description="任务状态")
    priority: int | None = Field(default=None, ge=1, le=5, description="优先级（1 最高，5 最低）")


class TaskRead(TaskBase):
    """Response model representing a persisted task."""

    id: int
    status: TaskStatus
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TaskListResponse(BaseModel):
    """Paginated list response for tasks."""

    items: list[TaskRead]
    total: int
    skip: int
    limit: int


class HealthResponse(BaseModel):
    """Health check response payload."""

    status: str
    app: str
    version: str
