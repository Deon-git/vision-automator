"""
通用扩展 - 跨软件可用的组合操作
"""
import time
from .base import Extension, ExtensionContext, ActionResult
from .registry import register_extension
from ..core.utils import ErrorCode


class GenericExtension(Extension):
    name = "generic"

    def search(self, ctx: ExtensionContext, keyword: str, y_filter_min: int = 100) -> ActionResult:
        """
        在当前窗口执行搜索（Ctrl+F + 输入 + OCR扫描结果）
        适用于微信、浏览器等大多数软件的搜索功能
        """
        start = time.time()
        result = ActionResult(success=False)

        # 1. Ctrl+F 打开搜索
        ctx.bot.key_combo('ctrl', 'f')
        time.sleep(0.5)

        # 2. 输入关键词
        ctx.bot.type_text(keyword)
        time.sleep(1.0)

        # 3. OCR识别结果
        screen = ctx.bot.capture()
        if screen is None:
            result.error = "Failed to capture window"
            result.error_code = ErrorCode.CAPTURE_FAILED
            return result

        detected = ctx.bot.ocr_text()

        # 4. 过滤匹配（跳过搜索框区域）
        matches = []
        for r in detected:
            text = r["text"]
            cy = int((r["box"][0][1] + r["box"][2][1]) / 2)
            if keyword.lower() in text.lower() and cy > y_filter_min:
                box = r["box"]
                cx = int((box[0][0] + box[2][0]) / 2)
                matches.append({
                    "text": text,
                    "center": (cx, cy),
                    "confidence": r["confidence"],
                    "box": r["box"]
                })

        result.data = {
            "keyword": keyword,
            "matches": matches,
            "total_detected": len(detected)
        }
        result.success = len(matches) > 0
        result.duration_ms = (time.time() - start) * 1000

        if not result.success:
            result.error = f"Keyword '{keyword}' not found in search results"
            result.error_code = ErrorCode.TEXT_NOT_FOUND

        return result

    def find_in_list(self, ctx: ExtensionContext, keyword: str, y_min: int = 80) -> ActionResult:
        """
        在列表中找到指定项并返回位置（不点击）
        适用于聊天列表、联系人列表等
        """
        start = time.time()
        result = ActionResult(success=False)

        screen = ctx.bot.capture()
        if screen is None:
            result.error = "Failed to capture window"
            result.error_code = ErrorCode.CAPTURE_FAILED
            return result

        detected = ctx.bot.ocr_text()
        matches = []
        for r in detected:
            text = r["text"]
            cy = int((r["box"][0][1] + r["box"][2][1]) / 2)
            if keyword.lower() in text.lower() and cy > y_min:
                box = r["box"]
                cx = int((box[0][0] + box[2][0]) / 2)
                matches.append({
                    "text": text,
                    "center": (cx, cy),
                    "confidence": r["confidence"]
                })

        # 按Y排序
        matches.sort(key=lambda m: m["center"][1])

        result.data = {"matches": matches, "count": len(matches)}
        result.success = len(matches) > 0
        result.duration_ms = (time.time() - start) * 1000

        if not result.success:
            result.error = f"'{keyword}' not found in list"
            result.error_code = ErrorCode.TEXT_NOT_FOUND

        return result

    def wait_for(self, ctx: ExtensionContext, text: str, timeout: float = 10) -> ActionResult:
        """等待文字出现在屏幕上"""
        start = time.time()
        result = ActionResult(success=False)
        success = ctx.bot.wait_for_text(text, timeout)
        result.success = success
        result.data = {"text": text, "waited_ms": (time.time() - start) * 1000}
        result.duration_ms = (time.time() - start) * 1000

        if not success:
            result.error = f"Text '{text}' did not appear within {timeout}s"
            result.error_code = ErrorCode.TIMEOUT

        return result

    def get_actions(self):
        return {
            "search": self.search,
            "find_in_list": self.find_in_list,
            "wait_for": self.wait_for
        }


# 自动注册
register_extension(GenericExtension())
