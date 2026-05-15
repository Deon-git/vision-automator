"""
平台抽象层 - 自动根据系统选择适配器
"""
import platform
from typing import Optional

from .base import PlatformAdapter


def get_platform_adapter() -> PlatformAdapter:
    """
    获取当前平台的适配器

    Returns:
        PlatformAdapter 实例
    """
    system = platform.system()

    if system == "Windows":
        from .windows import WindowsAdapter
        return WindowsAdapter()
    elif system == "Darwin":
        from .macos import MacOSAdapter
        return MacOSAdapter()
    elif system == "Linux":
        from .linux import LinuxAdapter
        return LinuxAdapter()
    else:
        # 默认用 Windows 作为 fallback
        from .windows import WindowsAdapter
        return WindowsAdapter()


__all__ = ["PlatformAdapter", "get_platform_adapter"]
