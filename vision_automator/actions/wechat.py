"""
微信专用动作 - 基于send_to_jingjing.py验证过的流程
"""
import time
from .base import ActionResult, ActionContext, track_step
from ..core.utils import ErrorCode


def _ensure_window_active(ctx: ActionContext):
    """确保微信窗口在前台 - 所有操作前必须调用"""
    ctx.bot.window.activate_window()
    time.sleep(0.4)


def search_contact(ctx: ActionContext, keyword: str) -> ActionResult:
    """
    搜索微信联系人（Ctrl+F方案）
    返回匹配的联系人信息
    """
    start = time.time()
    result = ActionResult(success=False)

    # 0. 先确保窗口在前台
    _ensure_window_active(ctx)

    # 1. Ctrl+F 打开搜索
    ctx.bot.key_combo('ctrl', 'f')
    time.sleep(0.5)
    track_step(result, "open_search", True)

    # 2. 输入关键词
    ctx.bot.type_text(keyword)
    time.sleep(1.0)
    track_step(result, "type_keyword", True, keyword)

    # 3. 截取搜索结果
    screen = ctx.bot.capture()
    if screen is None:
        result.error = "Failed to capture window"
        result.error_code = ErrorCode.CAPTURE_FAILED
        return result

    if ctx.debug:
        ctx.save_debug(screen, "search_contact")

    detected = ctx.bot.ocr_text()
    track_step(result, "ocr", len(detected) > 0, f"{len(detected)} items")

    # 4. 分析结果：找联系人卡片而不是搜索框
    # 搜索框在 Y<100 区域，联系人卡片在 Y 100-300 区域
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
            if cy > 100:  # 排除搜索框区域
                contact_matches.append(match_info)

    # 5. 选择最佳匹配（Y最小且在联系人区域内的）
    if contact_matches:
        contact_matches.sort(key=lambda m: m["center"][1])
        best = contact_matches[0]
    elif all_matches:
        all_matches.sort(key=lambda m: m["center"][1])
        best = all_matches[0]
    else:
        best = None

    result.data = {
        "keyword": keyword,
        "best_match": best,
        "all_matches": all_matches,
        "contact_matches": contact_matches,
        "total_detected": len(detected)
    }
    result.success = best is not None
    result.duration_ms = (time.time() - start) * 1000

    if not result.success:
        result.error = f"Contact '{keyword}' not found"
        result.error_code = ErrorCode.TEXT_NOT_FOUND

    return result


def open_chat_with_contact(ctx: ActionContext, contact_keyword: str) -> ActionResult:
    """打开联系人的聊天窗口"""
    _ensure_window_active(ctx)
    # 先搜索
    search_result = search_contact(ctx, contact_keyword)
    if not search_result.success:
        return search_result

    result = ActionResult(success=False)
    result.steps = search_result.steps

    # 点击联系人
    best = search_result.data["best_match"]
    cx, cy = best["center"]
    ctx.bot.click(cx, cy)
    time.sleep(1.0)
    track_step(result, "click_contact", True, f"Clicked at ({cx}, {cy})")

    result.data = {
        "contact_keyword": contact_keyword,
        "matched_text": best["text"],
        "clicked_at": (cx, cy)
    }
    result.success = True
    return result


def send_message(ctx: ActionContext, contact: str, message: str) -> ActionResult:
    """
    完整发消息流程（与send_to_jingjing.py相同逻辑）
    1. Ctrl+F搜索
    2. 输入联系人关键词
    3. OCR找联系人
    4. 点击联系人
    5. 输入消息
    6. Enter发送
    """
    start = time.time()
    result = ActionResult(success=False)

    # 0. 先确保窗口在前台
    _ensure_window_active(ctx)

    # 1. 搜索联系人
    track_step(result, "search_contact", True, contact)
    ctx.bot.key_combo('ctrl', 'f')
    time.sleep(0.5)
    ctx.bot.type_text(contact)
    time.sleep(1.0)

    # 2. OCR找人
    screen = ctx.bot.capture()
    if screen is None:
        result.error = "Failed to capture window"
        result.error_code = ErrorCode.CAPTURE_FAILED
        return result

    detected = ctx.bot.ocr_text()

    # 找联系人卡片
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
    track_step(result, "find_contact", True, text)

    # 3. 点击联系人
    ctx.bot.click(cx, cy)
    time.sleep(1.0)
    track_step(result, "click_contact", True, f"({cx}, {cy})")

    # 4. 输入消息
    ctx.bot.type_text(message)
    time.sleep(0.3)
    track_step(result, "type_message", True, message)

    # 5. 发送
    ctx.bot.press_key("enter")
    time.sleep(0.3)
    track_step(result, "send", True)

    result.data = {
        "contact": contact,
        "matched_text": text,
        "message": message,
        "clicked_at": (cx, cy)
    }
    result.success = True
    result.duration_ms = (time.time() - start) * 1000
    return result


def get_current_contact(ctx: ActionContext) -> ActionResult:
    """
    获取当前聊天对象名称
    通过OCR识别聊天窗口顶部区域
    """
    screen = ctx.bot.capture()
    if screen is None:
        return ActionResult(success=False, error="No window", error_code=ErrorCode.CAPTURE_FAILED)

    # 聊天窗口顶部（前80像素）通常包含联系人名字
    h, w = screen.shape[:2]
    top_height = min(80, h)
    top_region = screen[0:top_height, :]

    detected = ctx.bot.ocr.recognize_text(top_region)
    if not detected:
        return ActionResult(
            success=False,
            error="No text in title area",
            error_code=ErrorCode.OCR_NO_RESULTS
        )

    # 找最可能的联系人名字（排除"微信"等系统文字）
    names = [r for r in detected if r["text"] not in ["微信", "Q", "?", "搜索"]]
    result = ActionResult(success=bool(names))

    if names:
        best = names[0]
        result.data = {
            "name": best["text"],
            "confidence": best["confidence"],
            "all_candidates": [n["text"] for n in names]
        }
    else:
        result.data = {"all_text": [r["text"] for r in detected]}

    return result


def read_chat_messages(ctx: ActionContext, count: int = 5) -> ActionResult:
    """
    读取当前聊天窗口最近的消息
    通过OCR识别聊天消息区域
    """
    _ensure_window_active(ctx)
    screen = ctx.bot.capture()
    if screen is None:
        return ActionResult(success=False, error="No window", error_code=ErrorCode.CAPTURE_FAILED)

    h, w = screen.shape[:2]

    # 聊天消息在中间区域（大概15%-85%高度）
    top_cut = int(h * 0.1)
    bottom_cut = int(h * 0.9)
    chat_area = screen[top_cut:bottom_cut, :]

    detected = ctx.bot.ocr.recognize_text(chat_area)

    if not detected:
        return ActionResult(
            success=False,
            error="No messages detected",
            error_code=ErrorCode.OCR_NO_RESULTS
        )

    # 按Y坐标排序（从旧到新）
    detected.sort(key=lambda r: r["box"][0][1])

    # 根据X位置判断发送者（左侧=对方, 右侧=自己）
    messages = []
    mid_x = w / 2
    for r in detected[-count:]:
        box = r["box"]
        cx = int((box[0][0] + box[2][0]) / 2)
        sender = "自己" if cx > mid_x else "对方"

        messages.append({
            "sender": sender,
            "text": r["text"],
            "position_x": cx
        })

    return ActionResult(
        success=True,
        data={"messages": messages, "count": len(messages)}
    )


def get_last_message(ctx: ActionContext) -> ActionResult:
    """获取最后一条消息"""
    result = read_chat_messages(ctx, count=10)
    if result.success and result.data["messages"]:
        result.data["last_message"] = result.data["messages"][-1]
    return result


def reply(ctx: ActionContext, message: str) -> ActionResult:
    """
    回复当前聊天（在输入框输入消息并发送）
    前提：已在聊天窗口
    """
    result = ActionResult(success=False)

    _ensure_window_active(ctx)
    ctx.bot.type_text(message)
    time.sleep(0.3)
    track_step(result, "type", True, message)

    ctx.bot.press_key("enter")
    time.sleep(0.3)
    track_step(result, "send", True)

    result.success = True
    result.data = {"message": message}
    return result


def is_chat_open(ctx: ActionContext, contact: str) -> ActionResult:
    """检查是否正在和指定联系人聊天"""
    contact_result = get_current_contact(ctx)
    if not contact_result.success:
        return contact_result

    name = contact_result.data.get("name", "")
    is_match = contact in name or name in contact

    return ActionResult(
        success=is_match,
        data={
            "contact_found": name,
            "expected": contact,
            "is_match": is_match
        }
    )


def list_visible_contacts(ctx: ActionContext) -> ActionResult:
    """
    列出当前微信界面可见的联系人（聊天列表页）
    """
    screen = ctx.bot.capture()
    if screen is None:
        return ActionResult(success=False, error="No window")

    detected = ctx.bot.ocr_text()
    contacts = []
    for r in detected:
        text = r["text"].strip()
        cy = int((r["box"][0][1] + r["box"][2][1]) / 2)
        # 跳过搜索框和系统文字
        if cy > 60 and text not in ["微信", "Q", "?", "搜索", "文件传输助手"]:
            if len(text) >= 1:
                contacts.append({"name": text, "y": cy, "confidence": r["confidence"]})

    contacts.sort(key=lambda c: c["y"])
    return ActionResult(
        success=True,
        data={"contacts": contacts, "count": len(contacts)}
    )
