"""
图像识别模块 - 负责模板匹配和图像处理
低耦合设计，只提供视觉识别功能

新增：多尺度模板匹配 + PicoDet 图标检测接口
"""
import cv2
import numpy as np
from typing import Tuple, Optional, List, Dict, Any


class VisionMatcher:
    def __init__(self, threshold: float = 0.8):
        self.threshold = threshold
        self._picodet_detector = None  # PicoDet 检测器占位

    def find_template(
        self,
        screen_img: np.ndarray,
        template_img: np.ndarray,
        threshold: Optional[float] = None,
        use_multiscale: bool = True,
        scales: Optional[List[float]] = None
    ) -> Optional[Tuple[int, int]]:
        """
        在屏幕中查找模板图像，返回中心点坐标

        Args:
            screen_img: 屏幕图像
            template_img: 模板图像
            threshold: 阈值
            use_multiscale: 是否使用多尺度匹配（适配不同 DPI）
            scales: 缩放比例列表，默认 [0.8, 0.9, 1.0, 1.1, 1.2]
        """
        thresh = threshold or self.threshold

        if use_multiscale:
            return self._find_template_multiscale(screen_img, template_img, thresh, scales)
        else:
            return self._find_template_single(screen_img, template_img, thresh)

    def _find_template_single(
        self,
        screen_img: np.ndarray,
        template_img: np.ndarray,
        threshold: float
    ) -> Optional[Tuple[int, int]]:
        """单尺度模板匹配"""
        result = cv2.matchTemplate(screen_img, template_img, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(result)

        if max_val >= threshold:
            h, w = template_img.shape[:2]
            center_x = max_loc[0] + w // 2
            center_y = max_loc[1] + h // 2
            return (center_x, center_y)
        return None

    def _find_template_multiscale(
        self,
        screen_img: np.ndarray,
        template_img: np.ndarray,
        threshold: float,
        scales: Optional[List[float]] = None
    ) -> Optional[Tuple[int, int]]:
        """多尺度模板匹配 - 适配不同 DPI 和窗口大小"""
        if scales is None:
            scales = [0.8, 0.9, 1.0, 1.1, 1.2]

        best_score = 0.0
        best_loc = None
        best_scale = 1.0

        for scale in scales:
            # 缩放模板
            h, w = template_img.shape[:2]
            new_w = max(10, int(w * scale))
            new_h = max(10, int(h * scale))
            scaled_template = cv2.resize(template_img, (new_w, new_h))

            # 检查是否超过屏幕尺寸
            if new_h > screen_img.shape[0] or new_w > screen_img.shape[1]:
                continue

            # 匹配
            result = cv2.matchTemplate(screen_img, scaled_template, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, max_loc = cv2.minMaxLoc(result)

            if max_val > best_score:
                best_score = max_val
                best_loc = max_loc
                best_scale = scale

        if best_score >= threshold and best_loc is not None:
            h, w = template_img.shape[:2]
            scaled_w = int(w * best_scale)
            scaled_h = int(h * best_scale)
            center_x = best_loc[0] + scaled_w // 2
            center_y = best_loc[1] + scaled_h // 2
            return (center_x, center_y)
        return None

    def match_score(
        self,
        screen_img: np.ndarray,
        template_img: np.ndarray,
        use_multiscale: bool = True
    ) -> float:
        """获取匹配度分数"""
        if use_multiscale:
            scales = [0.8, 0.9, 1.0, 1.1, 1.2]
            best_score = 0.0
            for scale in scales:
                h, w = template_img.shape[:2]
                new_w = max(10, int(w * scale))
                new_h = max(10, int(h * scale))
                scaled_template = cv2.resize(template_img, (new_w, new_h))
                if new_h > screen_img.shape[0] or new_w > screen_img.shape[1]:
                    continue
                result = cv2.matchTemplate(screen_img, scaled_template, cv2.TM_CCOEFF_NORMED)
                _, max_val, _, _ = cv2.minMaxLoc(result)
                if max_val > best_score:
                    best_score = max_val
            return best_score
        else:
            result = cv2.matchTemplate(screen_img, template_img, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, _ = cv2.minMaxLoc(result)
            return max_val

    def find_all_templates(
        self,
        screen_img: np.ndarray,
        template_img: np.ndarray,
        threshold: Optional[float] = None,
        use_multiscale: bool = False
    ) -> List[Tuple[int, int]]:
        """查找所有匹配的模板"""
        thresh = threshold or self.threshold

        # 多尺度匹配只返回最佳位置，所以这里如果启用多尺度，只返回一个
        if use_multiscale:
            loc = self._find_template_multiscale(screen_img, template_img, thresh)
            return [loc] if loc else []

        # 单尺度返回所有
        result = cv2.matchTemplate(screen_img, template_img, cv2.TM_CCOEFF_NORMED)
        locations = np.where(result >= thresh)

        h, w = template_img.shape[:2]
        points = []
        for pt in zip(*locations[::-1]):
            center_x = pt[0] + w // 2
            center_y = pt[1] + h // 2
            points.append((center_x, center_y))
        return points

    # ========== PicoDet 图标检测兼容接口 ==========

    def set_icon_detector(self, detector: Any):
        """
        设置图标检测器（PicoDet 或其他）

        Args:
            detector: 检测器对象，需实现 detect() 方法
        """
        self._picodet_detector = detector

    def detect_icons(
        self,
        screen_img: np.ndarray,
        icon_classes: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        检测屏幕中的图标/按钮

        Args:
            screen_img: 屏幕图像
            icon_classes: 要检测的图标类别列表（None则检测所有）

        Returns:
            [{"class": "send", "bbox": (x1, y1, x2, y2), "center": (x, y), "confidence": 0.95}, ...]
        """
        if self._picodet_detector is None:
            return []

        try:
            return self._picodet_detector.detect(screen_img, icon_classes)
        except Exception:
            return []

    def find_icon(
        self,
        screen_img: np.ndarray,
        icon_class: str
    ) -> Optional[Tuple[int, int]]:
        """
        查找指定类别的图标

        Args:
            screen_img: 屏幕图像
            icon_class: 图标类别名称（如 "send", "search", "close"）

        Returns:
            中心点坐标 (x, y) 或 None
        """
        icons = self.detect_icons(screen_img, [icon_class])
        if icons:
            return icons[0]["center"]
        return None
