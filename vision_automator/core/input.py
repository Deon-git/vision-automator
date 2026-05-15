"""
输入控制模块 - 负责模拟鼠标和键盘操作
低耦合设计，只提供输入控制功能

新增：贝塞尔曲线鼠标移动 + 点击动作拆分
"""
import time
import random
import math
from pynput import mouse, keyboard
from typing import Tuple, Optional


class InputController:
    def __init__(self, human_like: bool = True):
        self.mouse_controller = mouse.Controller()
        self.keyboard_controller = keyboard.Controller()
        self.human_like = human_like

    def _random_delay(self, min_sec: float = 0.05, max_sec: float = 0.2):
        """添加随机延迟模拟真人操作"""
        if self.human_like:
            delay = random.uniform(min_sec, max_sec)
            time.sleep(delay)

    def _ease_out(self, t: float) -> float:
        """Ease Out 缓动函数 - 开始快，结束慢"""
        return t * (2 - t)

    def _cubic_bezier(self, t: float, p0: tuple, p1: tuple, p2: tuple, p3: tuple) -> tuple:
        """三次贝塞尔曲线计算"""
        t2 = t * t
        t3 = t2 * t
        mt = 1 - t
        mt2 = mt * mt
        mt3 = mt2 * mt

        x = mt3 * p0[0] + 3 * mt2 * t * p1[0] + 3 * mt * t2 * p2[0] + t3 * p3[0]
        y = mt3 * p0[1] + 3 * mt2 * t * p1[1] + 3 * mt * t2 * p2[1] + t3 * p3[1]
        return (int(x), int(y))

    def move_mouse(self, x: int, y: int, duration: Optional[float] = None, use_bezier: bool = True):
        """
        移动鼠标到指定位置

        Args:
            x: 目标 X
            y: 目标 Y
            duration: 移动时长（None则自动）
            use_bezier: 是否使用贝塞尔曲线（更自然）
        """
        if self.human_like and duration is None:
            duration = random.uniform(0.1, 0.3)

        start_x, start_y = self.mouse_controller.position

        # 如果距离很近，直接移动
        distance = math.hypot(x - start_x, y - start_y)
        if distance < 10:
            self.mouse_controller.position = (x, y)
            self._random_delay()
            return

        if self.human_like and use_bezier and duration > 0:
            # 贝塞尔曲线移动
            steps = int(duration / 0.01)
            if steps < 5:
                steps = 5

            # 控制点 - 随机偏移
            dx = x - start_x
            dy = y - start_y

            # 控制点 1 - 向随机方向偏移
            p1_offset = random.uniform(0.2, 0.5) * distance
            p1_angle = math.atan2(dy, dx) + random.uniform(-0.5, 0.5)
            p1 = (
                start_x + p1_offset * math.cos(p1_angle),
                start_y + p1_offset * math.sin(p1_angle)
            )

            # 控制点 2
            p2_offset = random.uniform(0.5, 0.8) * distance
            p2_angle = math.atan2(dy, dx) + random.uniform(-0.3, 0.3)
            p2 = (
                start_x + p2_offset * math.cos(p2_angle),
                start_y + p2_offset * math.sin(p2_angle)
            )

            p0 = (start_x, start_y)
            p3 = (x, y)

            for i in range(steps):
                t = i / steps
                ease_t = self._ease_out(t)
                current_x, current_y = self._cubic_bezier(ease_t, p0, p1, p2, p3)

                # 添加微小抖动（像素级）
                if i > 0 and i < steps - 1:
                    jitter_x = random.randint(-1, 1)
                    jitter_y = random.randint(-1, 1)
                    current_x += jitter_x
                    current_y += jitter_y

                self.mouse_controller.position = (current_x, current_y)
                time.sleep(0.01)

        elif duration > 0:
            # 线性移动（fallback）
            steps = int(duration / 0.01)
            for i in range(steps):
                progress = i / steps
                current_x = start_x + (x - start_x) * progress
                current_y = start_y + (y - start_y) * progress
                self.mouse_controller.position = (int(current_x), int(current_y))
                time.sleep(0.01)

        # 最后确保到达准确位置
        self.mouse_controller.position = (x, y)
        self._random_delay()

    def click(self, x: Optional[int] = None, y: Optional[int] = None, button: mouse.Button = mouse.Button.left):
        """
        点击鼠标（动作拆分版本）

        按下 → 随机延迟(80-200ms) → 释放 → 点击后停顿(50-150ms)
        """
        if x is not None and y is not None:
            self.move_mouse(x, y)

        # 按下
        self.mouse_controller.press(button)

        # 按压延迟（仿物理）
        if self.human_like:
            time.sleep(random.uniform(0.08, 0.2))
        else:
            self._random_delay(0.02, 0.1)

        # 释放
        self.mouse_controller.release(button)

        # 点击后停顿（给系统反应时间）
        if self.human_like:
            time.sleep(random.uniform(0.05, 0.15))
        else:
            self._random_delay()

    def type_text(self, text: str, delay_range: Tuple[float, float] = (0.05, 0.15)):
        """输入文本"""
        for char in text:
            self.keyboard_controller.press(char)
            self.keyboard_controller.release(char)
            if self.human_like:
                delay = random.uniform(*delay_range)
                time.sleep(delay)

    def press_key(self, key: str):
        """按下并释放一个键"""
        from pynput.keyboard import Key
        key_map = {
            "enter": Key.enter,
            "esc": Key.esc,
            "tab": Key.tab,
            "space": Key.space,
            "backspace": Key.backspace,
            "shift": Key.shift,
            "ctrl": Key.ctrl,
            "alt": Key.alt,
        }
        key_obj = key_map.get(key.lower(), key)
        self.keyboard_controller.press(key_obj)
        self.keyboard_controller.release(key_obj)

    def key_combo(self, *keys: str):
        """组合键（如 key_combo('ctrl', 'f') 实现 Ctrl+F）"""
        from pynput.keyboard import Key
        key_map = {
            "enter": Key.enter, "esc": Key.esc, "tab": Key.tab,
            "space": Key.space, "backspace": Key.backspace,
            "shift": Key.shift, "ctrl": Key.ctrl, "alt": Key.alt,
            "left": Key.left, "right": Key.right, "up": Key.up, "down": Key.down,
        }
        resolved = []
        for k in keys:
            resolved.append(key_map.get(k.lower(), k))

        # Press all
        for k in resolved:
            self.keyboard_controller.press(k)
        self._random_delay(0.05, 0.1)
        # Release all (in reverse order)
        for k in reversed(resolved):
            self.keyboard_controller.release(k)
        self._random_delay()

    def paste_text(self, text: str):
        """通过剪贴板粘贴文本（适用于中文）"""
        import subprocess
        import sys
        if sys.platform == 'win32':
            # Use PowerShell to set clipboard and send Ctrl+V
            ps = subprocess.Popen(
                ['powershell', '-Command', f'Set-Clipboard -Value "{text}"'],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE
            )
            ps.wait()
        self.key_combo('ctrl', 'v')

    def scroll(self, direction: str = "down", amount: int = 3):
        """滚轮滚动 direction: 'up' or 'down', amount: 滚动量"""
        dy = amount if direction == "down" else -amount
        for _ in range(abs(int(dy))):
            self.mouse_controller.scroll(0, 1 if dy > 0 else -1)
            self._random_delay(0.01, 0.03)

    def get_mouse_position(self) -> Tuple[int, int]:
        """获取当前鼠标位置"""
        return self.mouse_controller.position
