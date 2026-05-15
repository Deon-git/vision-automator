"""
屏幕截图模块 - 负责高速截图
低耦合设计，只提供截图功能
"""
import mss
import numpy as np
from typing import Tuple, Optional


class ScreenCapturer:
    def __init__(self):
        self.sct = mss.mss()

    def capture(self, monitor: int = 0) -> np.ndarray:
        """捕获指定显示器的全屏画面"""
        monitor_dict = self.sct.monitors[monitor]
        return self.capture_region(
            (monitor_dict["left"], monitor_dict["top"], monitor_dict["width"], monitor_dict["height"])
        )

    def capture_region(self, region: Tuple[int, int, int, int]) -> np.ndarray:
        """
        捕获指定区域的画面
        region: (left, top, width, height)
        """
        left, top, width, height = region
        monitor = {"top": top, "left": left, "width": width, "height": height}
        sct_img = self.sct.grab(monitor)
        img = np.array(sct_img)
        return img[:, :, :3]  # 去掉alpha通道，返回RGB

    def get_monitor_info(self, monitor: int = 0) -> dict:
        """获取显示器信息"""
        return self.sct.monitors[monitor]
