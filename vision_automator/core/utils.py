"""
工具模块 - 提供通用功能（重试、延时、JSON输出等）
"""
import json
import time
import random
from enum import Enum
from functools import wraps
from typing import Callable, Any, Optional


class ErrorCode(str, Enum):
    """标准化错误码"""
    WINDOW_NOT_FOUND = "WINDOW_NOT_FOUND"
    WINDOW_NOT_ACTIVE = "WINDOW_NOT_ACTIVE"
    OCR_UNAVAILABLE = "OCR_UNAVAILABLE"
    OCR_NO_RESULTS = "OCR_NO_RESULTS"
    TEXT_NOT_FOUND = "TEXT_NOT_FOUND"
    TEMPLATE_NOT_FOUND = "TEMPLATE_NOT_FOUND"
    TIMEOUT = "TIMEOUT"
    CAPTURE_FAILED = "CAPTURE_FAILED"
    INPUT_ERROR = "INPUT_ERROR"
    PARAM_ERROR = "PARAM_ERROR"
    UNKNOWN_ERROR = "UNKNOWN_ERROR"


def json_result(
    success: bool,
    data: Any = None,
    error: Optional[str] = None,
    error_code: Optional[str] = None,
    meta: Optional[dict] = None
) -> str:
    """统一JSON输出格式"""
    result = {
        "success": success,
        "data": data,
        "error": error,
        "error_code": error_code,
        "meta": meta or {}
    }
    return json.dumps(result, ensure_ascii=False, indent=2)


def human_delay(min_sec: float = 0.5, max_sec: float = 2.0):
    """随机延时，模拟真人操作节奏"""
    delay = random.uniform(min_sec, max_sec)
    time.sleep(delay)


def retry(max_attempts: int = 3, delay: float = 1.0):
    """重试装饰器"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_attempts - 1:
                        time.sleep(delay)
            raise last_exception
        return wrapper
    return decorator
