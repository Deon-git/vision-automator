"""
OCR相关命令
"""
import cv2
import json
from . import register_command
from .base import CommandResult, output_result, get_bot_from_args
from vision_automator.core.utils import ErrorCode


def cmd_ocr(args):
    """ocr: 识别所有文字"""
    bot = get_bot_from_args(args)

    if args.image:
        img = cv2.imread(args.image)
        if img is None:
            output_result(CommandResult(success=False, error=f"Cannot read {args.image}",
                                        error_code=ErrorCode.PARAM_ERROR, exit_code=1), args.json)
            return
        texts = bot.ocr.recognize_text(img) if bot.ocr else []
    else:
        texts = bot.ocr_text()

    if not bot.ocr:
        output_result(CommandResult(success=False, error="OCR not available",
                                    error_code=ErrorCode.OCR_UNAVAILABLE, exit_code=3), args.json)
        return

    items = [{"text": r["text"], "confidence": round(r["confidence"], 2),
              "center": [int((r["box"][0][0]+r["box"][2][0])/2), int((r["box"][0][1]+r["box"][2][1])/2)]}
             for r in texts]

    result = CommandResult(success=True, data={"texts": items, "count": len(items)})
    output_result(result, args.json)


def cmd_find_text(args):
    """find-text: 查找文字位置"""
    bot = get_bot_from_args(args)
    if not bot.ocr:
        output_result(CommandResult(success=False, error="OCR not available",
                                    error_code=ErrorCode.OCR_UNAVAILABLE, exit_code=3), args.json)
        return

    screen = bot.capture()
    if screen is None:
        output_result(CommandResult(success=False, error="No window",
                                    error_code=ErrorCode.WINDOW_NOT_FOUND, exit_code=2), args.json)
        return

    results = bot.ocr.recognize_text(screen)
    matches = []
    for r in results:
        if args.text.lower() in r["text"].lower() and r["confidence"] >= getattr(args, 'threshold', 0.5):
            box = r["box"]
            matches.append({
                "text": r["text"],
                "center": [int((box[0][0]+box[2][0])/2), int((box[0][1]+box[2][1])/2)],
                "confidence": round(r["confidence"], 2),
                "box": [[int(p[0]), int(p[1])] for p in box]
            })

    if matches:
        result = CommandResult(success=True, data={"matches": matches, "count": len(matches),
                                                    "best_match": matches[0]})
    else:
        result = CommandResult(success=False, error=f"Text '{args.text}' not found",
                               error_code=ErrorCode.TEXT_NOT_FOUND, exit_code=4)
    output_result(result, args.json)


def cmd_read_region(args):
    """read-region: 识别指定区域文字"""
    bot = get_bot_from_args(args)
    if not bot.ocr:
        output_result(CommandResult(success=False, error="OCR not available",
                                    error_code=ErrorCode.OCR_UNAVAILABLE, exit_code=3), args.json)
        return

    texts = bot.get_text_in_region(args.x1, args.y1, args.x2, args.y2)
    items = [{"text": r["text"], "confidence": round(r["confidence"], 2)} for r in texts]
    result = CommandResult(success=True, data={"texts": items, "count": len(items)})
    output_result(result, args.json)


register_command("ocr", cmd_ocr, "OCR recognize text in window or image", "ocr")
register_command("find-text", cmd_find_text, "Find text position (no click)", "ocr")
register_command("read-region", cmd_read_region, "OCR a specific region", "ocr")
