"""
扩展注册中心
"""
from typing import Dict, List, Optional, Callable
from .base import Extension


_extensions: Dict[str, Extension] = {}
_action_map: Dict[str, Callable] = {}


def register_extension(ext: Extension):
    """注册扩展"""
    _extensions[ext.name] = ext
    # 注册该扩展的所有动作
    for name, func in ext.get_actions().items():
        _action_map[name] = func


def get_extension(name: str) -> Optional[Extension]:
    """获取扩展"""
    return _extensions.get(name)


def list_extensions() -> List[str]:
    """列出所有扩展名称"""
    return list(_extensions.keys())


def get_action(name: str) -> Optional[Callable]:
    """获取动作"""
    return _action_map.get(name)


def list_actions() -> List[str]:
    """列出所有动作"""
    return list(_action_map.keys())
