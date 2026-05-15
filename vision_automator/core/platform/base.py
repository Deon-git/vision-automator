"""
平台抽象基类 - 定义统一的窗口管理接口
"""
from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any


class PlatformAdapter(ABC):
    """平台适配器基类"""

    @abstractmethod
    def get_window_list(self) -> List[Dict[str, Any]]:
        """
        获取所有可见窗口列表

        Returns:
            [{"title": "...", "hwnd": ..., "bounds": (x, y, w, h)}, ...]
        """
        pass

    @abstractmethod
    def find_window(self, title: str, exact: bool = False) -> Optional[Dict[str, Any]]:
        """
        查找窗口

        Args:
            title: 窗口标题
            exact: 是否精确匹配

        Returns:
            {"title": "...", "hwnd": ..., "bounds": (x, y, w, h)} 或 None
        """
        pass

    @abstractmethod
    def set_window_foreground(self, hwnd: Any) -> bool:
        """
        将窗口置顶

        Args:
            hwnd: 窗口句柄

        Returns:
            是否成功
        """
        pass

    @abstractmethod
    def get_window_bounds(self, hwnd: Any) -> Optional[tuple]:
        """
        获取窗口位置和大小

        Args:
            hwnd: 窗口句柄

        Returns:
            (x, y, width, height) 或 None
        """
        pass

    @abstractmethod
    def minimize_window(self, hwnd: Any) -> bool:
        """最小化窗口"""
        pass

    @abstractmethod
    def maximize_window(self, hwnd: Any) -> bool:
        """最大化窗口"""
        pass

    @abstractmethod
    def restore_window(self, hwnd: Any) -> bool:
        """恢复窗口"""
        pass

    @abstractmethod
    def get_scale_factor(self, hwnd: Any = None) -> float:
        """
        获取 DPI 缩放因子

        Returns:
            缩放比例（1.0 = 100%, 2.0 = 200%）
        """
        pass
