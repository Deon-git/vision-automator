"""
主自动化类 - 整合所有模块提供统一接口
"""
import cv2
import time
import numpy as np
from typing import Optional, Tuple, List
from .core import (
    ScreenCapturer,
    WindowManager,
    VisionMatcher,
    InputController,
    human_delay,
    retry,
    get_window_region,
    save_window_region
)
from .core.ocr import OCREngine


class Automator:
    def __init__(self, window_title: str = "微信", human_like: bool = True, state_path: Optional[str] = None):
        self.window = WindowManager(window_title)
        self.screen = ScreenCapturer()
        self.vision = VisionMatcher(threshold=0.7)
        self.input = InputController(human_like=human_like)
        self._ocr = None
        self._window_region = None
        self._window_title = window_title
        self._state_path = state_path

        # 尝试从状态通道加载
        self._try_load_window_region()

    def _try_load_window_region(self):
        """从状态通道加载窗口位置"""
        if self._state_path is not None or self._state_path != "__NO_STATE__":
            saved = get_window_region(self._window_title, self._state_path)
            if saved:
                self._window_region = saved

    def _save_window_region(self):
        """保存窗口位置到状态通道"""
        if self._state_path is not None and self._state_path == "__NO_STATE__":
            return
        if self._window_region:
            save_window_region(self._window_title, self._window_region, self._state_path)

    @property
    def ocr(self) -> Optional[OCREngine]:
        """懒加载OCR引擎"""
        if self._ocr is None and OCREngine.is_available():
            self._ocr = OCREngine()
        return self._ocr

    def capture(self) -> Optional[np.ndarray]:
        """截取当前窗口画面"""
        self._window_region = self.window.get_window_region()
        if self._window_region is None:
            return None
        self.window.activate_window()
        result = self.screen.capture_region(self._window_region)
        if result is not None:
            self._save_window_region()
        return result

    def capture_full(self) -> np.ndarray:
        """截取全屏"""
        return self.screen.capture()

    def screenshot_to_file(self, path: str) -> bool:
        """截取当前窗口并保存到文件"""
        screen = self.capture()
        if screen is None:
            return False
        cv2.imwrite(path, screen)
        return True

    @property
    def window_region(self) -> Optional[Tuple[int, int, int, int]]:
        """获取当前窗口区域 (left, top, width, height)"""
        return self._window_region

    def get_text_in_region(
        self, x1: int, y1: int, x2: int, y2: int
    ) -> List[dict]:
        """截取指定区域做OCR（相对窗口坐标）"""
        screen = self.capture()
        if screen is None:
            return []
        region = screen[y1:y2, x1:x2]
        if self.ocr is None:
            return []
        return self.ocr.recognize_text(region)

    @retry(max_attempts=3, delay=0.5)
    def click_template(
        self, template_path: str, threshold: Optional[float] = None
    ) -> bool:
        """点击匹配的模板"""
        screen = self.capture()
        if screen is None:
            return False
        # 支持中文路径
        template = cv2.imdecode(np.fromfile(template_path, dtype=np.uint8), cv2.IMREAD_COLOR)
        if template is None:
            # fallback to cv2.imread for ASCII paths
            template = cv2.imread(template_path)
        if template is None:
            return False
        pos = self.vision.find_template(screen, template, threshold)
        if pos is None:
            return False
        if self._window_region:
            abs_x = self._window_region[0] + pos[0]
            abs_y = self._window_region[1] + pos[1]
            self.input.click(abs_x, abs_y)
            human_delay(0.3, 0.8)
            return True
        return False

    @retry(max_attempts=3, delay=0.5)
    def click_text(
        self, target_text: str, threshold: float = 0.5, index: int = 0
    ) -> bool:
        """点击识别到的文字（需要OCR）
        index: 点击第几个匹配（0=第一个）
        """
        if self.ocr is None:
            return False
        screen = self.capture()
        if screen is None:
            return False

        matches = self.find_all_text(target_text, threshold)
        if not matches or index >= len(matches):
            return False

        pos = matches[index]
        if self._window_region:
            abs_x = self._window_region[0] + pos[0]
            abs_y = self._window_region[1] + pos[1]
            self.input.click(abs_x, abs_y)
            human_delay(0.3, 0.8)
            return True
        return False

    def click(self, x: int, y: int, absolute: bool = False):
        """点击指定位置

        Args:
            x, y: 坐标
            absolute: False=相对窗口(默认), True=绝对屏幕坐标

        Raises:
            ValueError: 如果用了相对坐标但没捕获过窗口（_window_region=None）
        """
        if not absolute:
            if self._window_region is None:
                raise ValueError(
                    "使用相对窗口坐标前必须先调用 capture() 捕获窗口，"
                    "或使用 absolute=True 传入绝对屏幕坐标"
                )
            x += self._window_region[0]
            y += self._window_region[1]
        self.input.click(x, y)

    def move_to(self, x: int, y: int, absolute: bool = False):
        """移动鼠标

        Args:
            x, y: 坐标
            absolute: False=相对窗口(默认), True=绝对屏幕坐标

        Raises:
            ValueError: 如果用了相对坐标但没捕获过窗口（_window_region=None）
        """
        if not absolute:
            if self._window_region is None:
                raise ValueError(
                    "使用相对窗口坐标前必须先调用 capture() 捕获窗口，"
                    "或使用 absolute=True 传入绝对屏幕坐标"
                )
            x += self._window_region[0]
            y += self._window_region[1]
        self.input.move_mouse(x, y)

    def type_text(self, text: str):
        """输入文本"""
        self.input.type_text(text)

    def press_key(self, key: str):
        """按下按键"""
        self.input.press_key(key)

    def key_combo(self, *keys: str):
        """组合键（如 Ctrl+F）"""
        self.input.key_combo(*keys)

    def paste_text(self, text: str):
        """通过剪贴板粘贴文本"""
        self.input.paste_text(text)

    def scroll(self, direction: str = "down", amount: int = 3):
        """滚轮滚动"""
        self.input.scroll(direction, amount)

    def ocr_text(self) -> list:
        """识别当前画面的所有文字"""
        if self.ocr is None:
            return []
        screen = self.capture()
        if screen is None:
            return []
        return self.ocr.recognize_text(screen)

    def find_text(
        self, text: str, threshold: float = 0.5
    ) -> Optional[Tuple[int, int]]:
        """查找文字在窗口中的相对位置（第一个匹配）"""
        matches = self.find_all_text(text, threshold)
        return matches[0] if matches else None

    def find_all_text(
        self, text: str, threshold: float = 0.5
    ) -> List[Tuple[int, int]]:
        """查找所有匹配文字的位置"""
        if self.ocr is None:
            return []
        screen = self.capture()
        if screen is None:
            return []
        results = self.ocr.recognize_text(screen)
        matches = []
        for r in results:
            if text.lower() in r["text"].lower() and r["confidence"] >= threshold:
                box = r["box"]
                cx = int((box[0][0] + box[2][0]) / 2)
                cy = int((box[0][1] + box[2][1]) / 2)
                matches.append((cx, cy))
        return matches

    def wait_for_text(
        self, text: str, timeout: float = 10, threshold: float = 0.5
    ) -> bool:
        """等待文字出现"""
        start = time.time()
        while time.time() - start < timeout:
            if self.find_text(text, threshold) is not None:
                return True
            time.sleep(0.5)
        return False

    def wait_until_text_gone(
        self, text: str, timeout: float = 10
    ) -> bool:
        """等待文字消失"""
        start = time.time()
        while time.time() - start < timeout:
            if self.find_text(text) is None:
                return True
            time.sleep(0.5)
        return False

    def is_window_ready(self) -> bool:
        """确认窗口是否准备好"""
        screen = self.capture()
        return screen is not None
