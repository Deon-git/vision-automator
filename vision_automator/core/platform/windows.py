"""
Windows 平台适配器 - 使用 pywin32
"""
import sys
from typing import Optional, List, Dict, Any

from .base import PlatformAdapter


class WindowsAdapter(PlatformAdapter):
    """Windows 平台实现"""

    def __init__(self):
        try:
            import win32gui
            import win32con
            import win32api
            self.win32gui = win32gui
            self.win32con = win32con
            self.win32api = win32api
        except ImportError:
            raise ImportError("pywin32 not installed, run: pip install pywin32")

    def get_window_list(self) -> List[Dict[str, Any]]:
        windows = []

        def callback(hwnd, _):
            if self.win32gui.IsWindowVisible(hwnd):
                title = self.win32gui.GetWindowText(hwnd)
                if title:
                    rect = self.win32gui.GetWindowRect(hwnd)
                    windows.append({
                        "title": title,
                        "hwnd": hwnd,
                        "bounds": (rect[0], rect[1], rect[2] - rect[0], rect[3] - rect[1])
                    })

        self.win32gui.EnumWindows(callback, None)
        return windows

    def find_window(self, title: str, exact: bool = False) -> Optional[Dict[str, Any]]:
        for win in self.get_window_list():
            if exact:
                if win["title"] == title:
                    return win
            else:
                if title in win["title"]:
                    return win
        return None

    def set_window_foreground(self, hwnd: Any) -> bool:
        try:
            # 先尝试恢复窗口
            if self.win32gui.IsIconic(hwnd):
                self.win32gui.ShowWindow(hwnd, self.win32con.SW_RESTORE)

            self.win32gui.SetForegroundWindow(hwnd)
            self.win32gui.SetFocus(hwnd)
            return True
        except Exception:
            return False

    def get_window_bounds(self, hwnd: Any) -> Optional[tuple]:
        try:
            rect = self.win32gui.GetWindowRect(hwnd)
            return (rect[0], rect[1], rect[2] - rect[0], rect[3] - rect[1])
        except Exception:
            return None

    def minimize_window(self, hwnd: Any) -> bool:
        try:
            self.win32gui.ShowWindow(hwnd, self.win32con.SW_MINIMIZE)
            return True
        except Exception:
            return False

    def maximize_window(self, hwnd: Any) -> bool:
        try:
            self.win32gui.ShowWindow(hwnd, self.win32con.SW_MAXIMIZE)
            return True
        except Exception:
            return False

    def restore_window(self, hwnd: Any) -> bool:
        try:
            self.win32gui.ShowWindow(hwnd, self.win32con.SW_RESTORE)
            return True
        except Exception:
            return False

    def get_scale_factor(self, hwnd: Any = None) -> float:
        try:
            # Windows 8.1+ DPI awareness
            hdc = self.win32gui.GetDC(0)
            dpi_x = self.win32api.GetDeviceCaps(hdc, 88)  # LOGPIXELSX
            self.win32gui.ReleaseDC(0, hdc)
            return dpi_x / 96.0
        except Exception:
            return 1.0
