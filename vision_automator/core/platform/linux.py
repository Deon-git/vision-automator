"""
Linux 平台适配器 - 使用 xdotool
"""
import sys
import subprocess
import shutil
from typing import Optional, List, Dict, Any

from .base import PlatformAdapter


class LinuxAdapter(PlatformAdapter):
    """Linux 平台完整实现"""

    def __init__(self):
        self.xdotool_path = shutil.which("xdotool")
        if not self.xdotool_path:
            raise ImportError("xdotool not found. Install with:\nsudo apt-get install xdotool\n# or\nsudo dnf install xdotool")

    def _run_cmd(self, cmd: List[str]) -> Optional[str]:
        """执行命令，返回 stdout 或 None"""
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                return result.stdout.strip()
        except Exception:
            pass
        return None

    def get_window_list(self) -> List[Dict[str, Any]]:
        """获取所有可见窗口列表"""
        output = self._run_cmd([self.xdotool_path, "search", "--onlyvisible", "--name", ".*"])
        windows = []
        if output:
            for line in output.splitlines():
                if line.strip():
                    wid = line.strip()
                    name = self._get_window_name(wid)
                    windows.append({"title": name or wid, "hwnd": wid, "bounds": (0, 0, 0, 0)})
        return windows

    def _get_window_name(self, wid: str) -> Optional[str]:
        """获取窗口名称"""
        output = self._run_cmd([self.xdotool_path, "getwindowname", wid])
        return output

    def find_window(self, title: str, exact: bool = False) -> Optional[Dict[str, Any]]:
        """查找窗口"""
        args = [self.xdotool_path, "search", "--onlyvisible"]
        if exact:
            args.extend(["--name", f"^{title}$"])
        else:
            args.extend(["--name", title])
        output = self._run_cmd(args)
        if output:
            wids = output.splitlines()
            if wids:
                wid = wids[0].strip()
                name = self._get_window_name(wid) or title
                return {"title": name, "hwnd": wid, "bounds": self._get_window_bounds_by_id(wid)}
        return None

    def _get_window_bounds_by_id(self, wid: str) -> Optional[tuple]:
        """通过 wid 获取窗口边界"""
        output = self._run_cmd([self.xdotool_path, "getwindowgeometry", "--shell", wid])
        if output:
            x = y = w = h = 0
            for line in output.splitlines():
                if line.startswith("X="):
                    x = int(line.split("=", 1)[1])
                elif line.startswith("Y="):
                    y = int(line.split("=", 1)[1])
                elif line.startswith("WIDTH="):
                    w = int(line.split("=", 1)[1])
                elif line.startswith("HEIGHT="):
                    h = int(line.split("=", 1)[1])
            return (x, y, w, h)
        return None

    def set_window_foreground(self, hwnd: Any) -> bool:
        """激活窗口"""
        return self._run_cmd([self.xdotool_path, "windowactivate", str(hwnd)]) is not None

    def get_window_bounds(self, hwnd: Any) -> Optional[tuple]:
        """获取窗口边界"""
        return self._get_window_bounds_by_id(str(hwnd))

    def minimize_window(self, hwnd: Any) -> bool:
        """最小化窗口"""
        return self._run_cmd([self.xdotool_path, "windowminimize", str(hwnd)]) is not None

    def maximize_window(self, hwnd: Any) -> bool:
        """最大化窗口"""
        return self._run_cmd([self.xdotool_path, "windowactivate", str(hwnd)]) is not None

    def restore_window(self, hwnd: Any) -> bool:
        """恢复窗口"""
        return self._run_cmd([self.xdotool_path, "windowactivate", str(hwnd)]) is not None

    def get_scale_factor(self, hwnd: Any = None) -> float:
        """获取 DPI 缩放因子"""
        # 简单实现，默认 1.0
        return 1.0
