"""
Skill基类 - 所有自定义Skill需要继承此类
"""
from typing import Dict, Any, Optional
from ..automator import Automator


class SkillContext:
    """Skill执行上下文"""
    def __init__(self, bot: Automator, config: Optional[Dict[str, Any]] = None):
        self.bot = bot
        self.config = config or {}
        self.state: Dict[str, Any] = {}


class Skill:
    """Skill基类"""
    name: str = ""
    description: str = ""
    version: str = "1.0.0"

    def __init__(self, context: SkillContext):
        self.ctx = context
        self.bot = context.bot
        self.config = context.config

    @property
    def state(self):
        return self.ctx.state

    def execute(self, **kwargs) -> Any:
        """
        执行Skill，子类必须实现此方法
        """
        raise NotImplementedError

    def cleanup(self):
        """清理资源，可选实现"""
        pass
