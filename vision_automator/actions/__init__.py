"""
动作模块 - 可复用的组合操作
"""
from .base import ActionResult, ActionContext
from . import generic
from . import wechat

# 动作注册表
_actions = {}

def _register(mod):
    for name in dir(mod):
        obj = getattr(mod, name)
        if callable(obj) and not name.startswith('_') and name != 'ActionContext':
            _actions[name] = obj

_register(generic)
_register(wechat)


def get_action(name: str):
    """按名称获取动作函数"""
    return _actions.get(name)


def list_actions() -> list:
    """列出所有可用动作"""
    return sorted(_actions.keys())


__all__ = ["ActionResult", "ActionContext", "get_action", "list_actions"]
