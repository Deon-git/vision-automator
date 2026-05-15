"""
Extension 层 - 统一扩展接口
"""
from .base import Extension, ExtensionContext, ActionResult
from .registry import (
    register_extension,
    get_extension, list_extensions,
    get_action, list_actions
)

__all__ = [
    "Extension", "ExtensionContext", "ActionResult",
    "register_extension",
    "get_extension", "list_extensions",
    "get_action", "list_actions"
]
