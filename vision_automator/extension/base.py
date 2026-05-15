"""
Extension 基类 - 统一扩展接口
"""
from typing import Dict, Callable, Any, Optional


class ActionResult:
    """动作执行结果"""
    def __init__(self, success: bool = True, data: Any = None,
                 error: Optional[str] = None, error_code: Optional[str] = None):
        self.success = success
        self.data = data
        self.error = error
        self.error_code = error_code


class ExtensionContext:
    """扩展执行上下文"""
    def __init__(self, bot=None, debug: bool = False):
        self.bot = bot
        self.debug = debug


class Extension:
    """扩展基类"""
    name: str = ""

    def get_actions(self) -> Dict[str, Callable]:
        """
        返回此扩展提供的动作字典
        格式: { "action_name": action_function }
        """
        raise NotImplementedError()
