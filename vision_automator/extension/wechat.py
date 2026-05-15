"""
微信扩展 - 微信专用功能
"""
import time
from .base import Extension, ExtensionContext, ActionResult
from .registry import register_extension
from ..core.utils import ErrorCode


class WechatExtension(Extension):
    name = "wechat"

    def _ensure_window_active(self, ctx: ExtensionContext):
        """确保微信窗口在前台"""
        ctx.bot.window.activate_window()
        time.sleep(0.4)

    def search_contact(self, ctx: ExtensionContext, keyword: str) -> ActionResult:
        """搜索微信联系人（Ctrl+F方案）"""
        start = time.time()
        result = ActionResult(success=False)

        self._ensure_window_active(ctx)

        ctx.bot.key_combo('ctrl', 'f')
        time.sleep(0.5)
        ctx.bot.type_text(keyword)
        time.sleep(1.0)

        screen = ctx.bot.capture()
        if screen is None:
            result.error = "Failed to capture window"
            result.error_code = ErrorCode.CAPTURE_FAILED
            return result

        detected = ctx.bot.ocr_text()

        all_matches = []
        contact_matches = []
        for r in detected:
            text = r["text"]
            cy = int((r["box"][0][1] + r["box"][2][1]) / 2)
            cx = int((r["box"][0][0] + r["box"][2][0]) / 2)
            if keyword in text:
                match_info = {
                    "text": text,
                    "center": (cx, cy),
                    "confidence": r["confidence"],
                    "box": r["box"]
                }
                all_matches.append(match_info)
                if cy > 100:
                    contact_matches.append(match_info)

        best = None
        if contact_matches:
            contact_matches.sort(key=lambda m: m["center"][1])
            best = contact_matches[0]
        elif all_matches:
            all_matches.sort(key=lambda m: m["center"][1])
            best = all_matches[0]

        result.data = {
            "keyword": keyword,
            "best_match": best,
            "contact_matches": contact_matches
        }
        result.success = best is not None
        result.duration_ms = (time.time() - start) * 1000

        if not result.success:
            result.error = f"Contact '{keyword}' not found"
            result.error_code = ErrorCode.TEXT_NOT_FOUND

        return result

    def send_message(self, ctx: ExtensionContext, contact: str, message: str) -> ActionResult:
        """完整发消息流程"""
        start = time.time()
        result = ActionResult(success=False)

        self._ensure_window_active(ctx)

        ctx.bot.key_combo('ctrl', 'f')
        time.sleep(0.5)
        ctx.bot.type_text(contact)
        time.sleep(1.0)

        screen = ctx.bot.capture()
        if screen is None:
            result.error = "Failed to capture window"
            result.error_code = ErrorCode.CAPTURE_FAILED
            return result

        detected = ctx.bot.ocr_text()

        candidates = []
        for r in detected:
            text = r["text"]
            cy = int((r["box"][0][1] + r["box"][2][1]) / 2)
            if contact in text and cy > 100:
                box = r["box"]
                cx = int((box[0][0] + box[2][0]) / 2)
                candidates.append((cy, cx, cy, text, box))

        if not candidates:
            result.error = f"Contact '{contact}' not found"
            result.error_code = ErrorCode.TEXT_NOT_FOUND
            return result

        candidates.sort()
        _, cx, cy, text, box = candidates[0]
        ctx.bot.click(cx, cy)
        time.sleep(1.0)

        ctx.bot.type_text(message)
        time.sleep(0.3)
        ctx.bot.press_key("enter")
        time.sleep(0.3)

        result.data = {
            "contact": contact,
            "matched_text": text,
            "message": message,
            "clicked_at": (cx, cy)
        }
        result.success = True
        result.duration_ms = (time.time() - start) * 1000
        return result

    def reply(self, ctx: ExtensionContext, message: str) -> ActionResult:
        """回复当前聊天"""
        self._ensure_window_active(ctx)
        ctx.bot.type_text(message)
        time.sleep(0.3)
        ctx.bot.press_key("enter")
        time.sleep(0.3)
        return ActionResult(success=True, data={"message": message})

    def get_current_contact(self, ctx: ExtensionContext) -> ActionResult:
        """获取当前聊天对象名称"""
        screen = ctx.bot.capture()
        if screen is None:
            return ActionResult(success=False, error="No window", error_code=ErrorCode.CAPTURE_FAILED)

        h, w = screen.shape[:2]
        top_height = min(80, h)
        top_region = screen[0:top_height, :]

        detected = ctx.bot.ocr.recognize_text(top_region) if ctx.bot.ocr else []
        names = [r for r in detected if r["text"] not in ["微信", "Q", "?", "搜索"]]
        if names:
            return ActionResult(
                success=True,
                data={
                    "name": names[0]["text"],
                    "confidence": names[0]["confidence"],
                    "all_candidates": [n["text"] for n in names]
                }
            )
        return ActionResult(success=False, error="No contact found", error_code=ErrorCode.OCR_NO_RESULTS)

    def get_actions(self):
        return {
            "search_contact": self.search_contact,
            "send_message": self.send_message,
            "reply": self.reply,
            "get_current_contact": self.get_current_contact
        }


register_extension(WechatExtension())
