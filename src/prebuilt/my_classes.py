from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class TaskStatus(Enum):
    PENDING = "待处理"
    COMPLETED = "已完成"
    FAILED = "失败"


@dataclass
class ServiceTask:
    task_id: str
    description: str
    status: TaskStatus = TaskStatus.PENDING
    created_at: datetime = None
    result: str = None

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now()
