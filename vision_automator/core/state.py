"""
状态通道模块 - 让 CLI 命令之间可以共享状态（如 window_region）
"""
import json
import os
import tempfile
from typing import Optional, Dict, Any, Tuple


def get_state_path(custom_path: Optional[str] = None) -> str:
    """获取状态文件路径"""
    if custom_path:
        return custom_path
    temp_dir = tempfile.gettempdir()
    return os.path.join(temp_dir, "vision_automator_state.json")


def load_state(custom_path: Optional[str] = None) -> Dict[str, Any]:
    """加载状态"""
    path = get_state_path(custom_path)
    if not os.path.exists(path):
        return {}
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def save_state(state: Dict[str, Any], custom_path: Optional[str] = None):
    """保存状态"""
    path = get_state_path(custom_path)
    try:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def get_window_region(window_title: str, custom_path: Optional[str] = None) -> Optional[Tuple[int, int, int, int]]:
    """从状态获取窗口区域"""
    state = load_state(custom_path)
    key = f"window:{window_title}"
    if key in state and "region" in state[key]:
        return tuple(state[key]["region"])
    return None


def save_window_region(window_title: str, region: Tuple[int, int, int, int], custom_path: Optional[str] = None):
    """保存窗口区域到状态"""
    state = load_state(custom_path)
    key = f"window:{window_title}"
    if key not in state:
        state[key] = {}
    state[key]["region"] = list(region)
    state[key]["last_used"] = os.times()[4] if hasattr(os, 'times') else 0
    save_state(state, custom_path)


def clear_state(custom_path: Optional[str] = None):
    """清空状态"""
    path = get_state_path(custom_path)
    if os.path.exists(path):
        try:
            os.remove(path)
        except Exception:
            pass

