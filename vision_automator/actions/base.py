"""
动作基础模块 - ActionResult 和 ActionContext
"""
from dataclasses import dataclass, field
from typing import Any, Optional, List
import time


@dataclass
class ActionResult:
    """统一动作返回结果"""
    success: bool
    data: Optional[dict] = None
    error: Optional[str] = None
    error_code: Optional[str] = None
    debug_screenshots: List[str] = field(default_factory=list)
    duration_ms: float = 0
    steps: List[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "success": self.success,
            "data": self.data,
            "error": self.error,
            "error_code": self.error_code,
            "duration_ms": self.duration_ms,
            "steps": self.steps
        }


@dataclass
class ActionContext:
    """动作执行上下文"""
    bot: Any  # Automator 实例
    debug: bool = False
    debug_dir: str = "."

    def save_debug(self, img, name: str) -> str:
        """保存调试截图，返回路径"""
        import cv2
        path = f"{self.debug_dir}/debug_action_{name}.png"
        cv2.imwrite(path, img)
        return path


def track_step(action_result: ActionResult, step_name: str, success: bool, detail: str = ""):
    """给ActionResult添加步骤记录"""
    action_result.steps.append({
        "name": step_name,
        "success": success,
        "detail": detail
    })
