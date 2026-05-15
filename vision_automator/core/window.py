"""
窗口管理模块 - 负责定位和管理应用窗口
低耦合设计，只提供窗口操作功能

更新：使用 platform 抽象层实现跨平台
"""
import time
from typing import List, Optional, Tuple, Any

from .platform import get_platform_adapter, PlatformAdapter


class WindowManager:
    def __init__(self, window_title: str = "微信"):
        self.window_title = window_title
        self._platform: PlatformAdapter = get_platform_adapter()
        self._cached_hwnd: Any = None

    def find_window(self, title_contains: Optional[str] = None) -> Optional[Any]:
        """
        根据标题查找窗口，优先精确匹配

        Returns:
            窗口句柄（平台特定）或 None
        """
        search_title = title_contains or self.window_title

        # 先尝试精确匹配
        win = self._platform.find_window(search_title, exact=True)
        if win:
            self._cached_hwnd = win["hwnd"]
            return win["hwnd"]

        # 再尝试模糊匹配
        win = self._platform.find_window(search_title, exact=False)
        if win:
            self._cached_hwnd = win["hwnd"]
            return win["hwnd"]

        return None

    def get_window_region(self, hwnd: Optional[Any] = None) -> Optional[Tuple[int, int, int, int]]:
        """
        获取窗口区域 (left, top, width, height)
        """
        win_hwnd = hwnd or self._cached_hwnd or self.find_window()
        if not win_hwnd:
            return None

        bounds = self._platform.get_window_bounds(win_hwnd)
        return bounds

    def activate_window(self, hwnd: Optional[Any] = None) -> bool:
        """
        激活窗口到前台
        """
        win_hwnd = hwnd or self._cached_hwnd or self.find_window()
        if not win_hwnd:
            return False

        try:
            # 先恢复（如果最小化）
            self._platform.restore_window(win_hwnd)
            time.sleep(0.1)

            # 置顶
            success = self._platform.set_window_foreground(win_hwnd)
            time.sleep(0.3)
            return success
        except Exception:
            return False

    def minimize_window(self, hwnd: Optional[Any] = None) -> bool:
        """最小化窗口"""
        win_hwnd = hwnd or self._cached_hwnd or self.find_window()
        if not win_hwnd:
            return False
        return self._platform.minimize_window(win_hwnd)

    def maximize_window(self, hwnd: Optional[Any] = None) -> bool:
        """最大化窗口"""
        win_hwnd = hwnd or self._cached_hwnd or self.find_window()
        if not win_hwnd:
            return False
        return self._platform.maximize_window(win_hwnd)

    def get_scale_factor(self, hwnd: Optional[Any] = None) -> float:
        """获取 DPI 缩放因子"""
        win_hwnd = hwnd or self._cached_hwnd
        return self._platform.get_scale_factor(win_hwnd)

    def get_window_list(self) -> List[dict]:
        """获取所有可见窗口列表"""
        return self._platform.get_window_list()
