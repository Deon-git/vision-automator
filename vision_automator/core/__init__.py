"""
核心模块
"""
from .screen import ScreenCapturer
from .window import WindowManager
from .vision import VisionMatcher
from .ocr import OCREngine
from .input import InputController
from .utils import human_delay, retry, json_result, ErrorCode
from .state import (
    load_state, save_state,
    get_window_region, save_window_region,
    clear_state, get_state_path
)

__all__ = [
    "ScreenCapturer",
    "WindowManager",
    "VisionMatcher",
    "OCREngine",
    "InputController",
    "human_delay",
    "retry",
    "json_result",
    "ErrorCode",
    "load_state", "save_state",
    "get_window_region", "save_window_region",
    "clear_state", "get_state_path"
]
