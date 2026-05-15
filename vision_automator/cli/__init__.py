"""
CLI命令注册系统
每个命令文件调用 register_command() 自动加入CLI
"""
import sys

_registry = {}


def register_command(name: str, handler, description: str = "", category: str = "atomic"):
    """注册命令到CLI - 新命令只需调用这个"""
    _registry[name] = {
        "handler": handler,
        "description": description,
        "category": category
    }


def get_command(name: str):
    """获取命令处理器"""
    return _registry.get(name)


def list_commands(category: str = None) -> list:
    """列出命令"""
    if category:
        return [(n, i) for n, i in _registry.items() if i["category"] == category]
    return sorted(_registry.items())


def list_categories() -> list:
    """列出所有类别"""
    cats = set(i["category"] for i in _registry.values())
    return sorted(cats)


# 自动发现并导入所有命令模块
import importlib
import os

_cmd_dir = os.path.dirname(__file__)
for fname in os.listdir(_cmd_dir):
    if fname.endswith('.py') and not fname.startswith('_'):
        mod_name = fname[:-3]
        try:
            importlib.import_module(f"vision_automator.cli.{mod_name}")
        except Exception as e:
            print(f"[WARN] Failed to load command module '{mod_name}': {e}", file=sys.stderr)
