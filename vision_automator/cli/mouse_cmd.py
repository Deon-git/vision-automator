"""
鼠标相关命令
"""
from . import register_command
from .base import CommandResult, output_result, get_bot_from_args
from vision_automator.core.utils import ErrorCode


def cmd_click_at(args):
    """click-at: 点击指定坐标"""
    bot = get_bot_from_args(args)
    absolute = getattr(args, 'absolute', False)
    try:
        bot.click(args.x, args.y, absolute=absolute)
        output_result(CommandResult(success=True, data={"x": args.x, "y": args.y, "absolute": absolute}), args.json)
    except ValueError as e:
        output_result(CommandResult(success=False, error=str(e), error_code=ErrorCode.PARAM_ERROR, exit_code=2), args.json)


def cmd_click_text(args):
    """click-text: 点击文字"""
    bot = get_bot_from_args(args)
    if not bot.ocr:
        output_result(CommandResult(success=False, error="OCR not available",
                                    error_code=ErrorCode.OCR_UNAVAILABLE, exit_code=3), args.json)
        return

    index = getattr(args, 'index', 0)
    ok = bot.click_text(args.text, threshold=getattr(args, 'threshold', 0.5), index=index)

    if ok:
        output_result(CommandResult(success=True, data={"text": args.text, "index": index}), args.json)
    else:
        output_result(CommandResult(success=False, error=f"Text '{args.text}' not found or click failed",
                                    error_code=ErrorCode.TEXT_NOT_FOUND, exit_code=4), args.json)


def cmd_click_template(args):
    """click-template: 模板匹配点击"""
    bot = get_bot_from_args(args)
    ok = bot.click_template(args.template, threshold=getattr(args, 'threshold', None))

    if ok:
        output_result(CommandResult(success=True, data={"template": args.template}), args.json)
    else:
        output_result(CommandResult(success=False, error=f"Template '{args.template}' not matched",
                                    error_code=ErrorCode.TEMPLATE_NOT_FOUND, exit_code=4), args.json)


def cmd_move_to(args):
    """move-to: 移动鼠标"""
    bot = get_bot_from_args(args)
    try:
        bot.move_to(args.x, args.y, absolute=getattr(args, 'absolute', False))
        output_result(CommandResult(success=True, data={"x": args.x, "y": args.y}), args.json)
    except ValueError as e:
        output_result(CommandResult(success=False, error=str(e), error_code=ErrorCode.PARAM_ERROR, exit_code=2), args.json)


def cmd_scroll(args):
    """scroll: 滚轮滚动"""
    bot = get_bot_from_args(args)
    bot.scroll(direction=getattr(args, 'direction', 'down'), amount=getattr(args, 'amount', 3))
    output_result(CommandResult(success=True, data={"direction": args.direction, "amount": args.amount}), args.json)


register_command("click-at", cmd_click_at, "Click at coordinates", "mouse")
register_command("click-text", cmd_click_text, "Click on recognized text", "mouse")
register_command("click-template", cmd_click_template, "Click on template match", "mouse")
register_command("move-to", cmd_move_to, "Move mouse to coordinates", "mouse")
register_command("scroll", cmd_scroll, "Mouse scroll", "mouse")
