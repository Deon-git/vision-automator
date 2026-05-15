"""
OCR文字识别模块 - 负责识别画面中的文字
低耦合设计，只提供OCR功能
使用PaddleOCR（百度开源，中文识别效果好）

新增：PaddleStructure 版面分析集成
"""
import numpy as np
from typing import List, Tuple, Optional, Dict, Any

# OCR是可选的
_OCR_AVAILABLE = False
try:
    from paddleocr import PaddleOCR, PPStructure
    _OCR_AVAILABLE = True
except ImportError:
    pass
except Exception:
    # 其他错误也标记为不可用
    pass


class OCREngine:
    def __init__(self, lang_list: List[str] = ["ch", "en"], enable_structure: bool = False):
        """
        OCR 引擎

        Args:
            lang_list: 语言列表
            enable_structure: 是否启用版面分析（PaddleStructure）
        """
        if not _OCR_AVAILABLE:
            raise ImportError("PaddleOCR not installed. Run: pip install paddleocr paddlepaddle")
        # PaddleOCR的lang参数: ch=中英文, en=英文
        lang = "ch" if "ch" in lang_list or "ch_sim" in lang_list else "en"
        self.reader = PaddleOCR(use_angle_cls=True, lang=lang, show_log=False, use_gpu=False)

        # 版面分析器（延迟初始化）
        self._structure_engine = None
        self._enable_structure = enable_structure

    def _get_structure_engine(self):
        """获取版面分析引擎（延迟初始化）"""
        if self._structure_engine is None and _OCR_AVAILABLE:
            try:
                self._structure_engine = PPStructure(show_log=False, layout=True, table=False, ocr=False)
            except Exception:
                pass
        return self._structure_engine

    def recognize_text(self, img: np.ndarray) -> List[dict]:
        """识别图片中的所有文字，返回位置和内容"""
        result = self.reader.ocr(img, cls=True)
        if not result or not result[0]:
            return []

        outputs = []
        for line in result[0]:
            box = line[0]  # [[x1,y1],[x2,y2],[x3,y3],[x4,y4]]
            text_info = line[1]
            text = text_info[0]
            confidence = text_info[1]

            # 计算中心点
            center_x = int((box[0][0] + box[2][0]) / 2)
            center_y = int((box[0][1] + box[2][1]) / 2)

            outputs.append({
                "box": box,
                "text": text,
                "confidence": confidence,
                "center": (center_x, center_y)
            })
        return outputs

    def find_text_position(
        self,
        img: np.ndarray,
        target_text: str,
        threshold: float = 0.5
    ) -> Optional[Tuple[int, int]]:
        """查找指定文字的中心位置"""
        results = self.recognize_text(img)
        for res in results:
            if target_text.lower() in res["text"].lower() and res["confidence"] >= threshold:
                return res["center"]
        return None

    def analyze_layout(self, img: np.ndarray) -> List[Dict[str, Any]]:
        """
        版面分析 - 识别页面结构区域

        Returns:
            [{"type": "text", "bbox": (x1,y1,x2,y2)},
             {"type": "title", "bbox": ...},
             {"type": "figure", "bbox": ...},
             {"type": "table", "bbox": ...}, ...]
        """
        engine = self._get_structure_engine()
        if engine is None:
            return []

        try:
            result = engine(img)
            regions = []
            if result:
                for region in result:
                    region_type = region.get("type", "unknown")
                    bbox = region.get("bbox", [0, 0, 0, 0])
                    regions.append({
                        "type": region_type,
                        "bbox": (int(bbox[0]), int(bbox[1]), int(bbox[2]), int(bbox[3]))
                    })
            return regions
        except Exception:
            return []

    def find_regions_by_type(
        self,
        img: np.ndarray,
        region_type: str
    ) -> List[Dict[str, Any]]:
        """
        查找指定类型的区域

        Args:
            img: 图像
            region_type: 区域类型（"text", "title", "figure", "table" 等）

        Returns:
            区域列表
        """
        regions = self.analyze_layout(img)
        return [r for r in regions if r["type"].lower() == region_type.lower()]

    @classmethod
    def is_available(cls) -> bool:
        """检查OCR是否可用"""
        return _OCR_AVAILABLE

    @classmethod
    def is_structure_available(cls) -> bool:
        """检查版面分析是否可用"""
        if not _OCR_AVAILABLE:
            return False
        try:
            # 尝试导入
            from paddleocr import PPStructure
            return True
        except Exception:
            return False
