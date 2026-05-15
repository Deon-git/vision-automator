"""
领域基类 - 各软件领域继承此类
"""
from typing import List, Optional
from ..actions.base import ActionResult, ActionContext


class DomainBase:
    """软件领域基类"""
    name: str = "base"
    window_title: str = ""

    def __init__(self, automator):
        self.bot = automator

    def is_active(self) -> bool:
        """检查软件窗口是否激活"""
        return self.bot.is_window_ready()

    def activate(self) -> bool:
        """激活软件窗口"""
        self.bot.capture()
        return self.bot.window_region is not None

    def get_visible_text(self) -> List[str]:
        """获取当前窗口所有可见文字"""
        results = self.bot.ocr_text()
        return [r["text"] for r in results]

    def get_actions(self) -> List[str]:
        """获取该领域的可用动作列表"""
        return [m for m in dir(self) if not m.startswith('_') and callable(getattr(self, m))]

    def make_context(self) -> ActionContext:
        """创建动作上下文"""
        return ActionContext(bot=self.bot)
