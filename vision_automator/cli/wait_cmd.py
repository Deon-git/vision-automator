"""
等待命令
"""
import time
from . import register_command
from .base import CommandResult, output_result, get_bot_from_args
from vision_automator.core.utils import ErrorCode


def cmd_wait(args):
    """wait: 等待条件"""
    if getattr(args, 'duration', None):
        time.sleep(args.duration)
        output_result(CommandResult(success=True, data={"waited": f"{args.duration}s"}), args.json)
    elif getattr(args, 'text_visible', None):
        bot = get_bot_from_args(args)
        ok = bot.wait_for_text(args.text_visible, timeout=getattr(args, 'timeout', 10))
        if ok:
            output_result(CommandResult(success=True, data={"text": args.text_visible, "appeared": True}), args.json)
        else:
            output_result(CommandResult(success=False, error=f"Text '{args.text_visible}' not appeared",
                                        error_code=ErrorCode.TIMEOUT, exit_code=5), args.json)
    elif getattr(args, 'text_gone', None):
        bot = get_bot_from_args(args)
        ok = bot.wait_until_text_gone(args.text_gone, timeout=getattr(args, 'timeout', 10))
        if ok:
            output_result(CommandResult(success=True, data={"text": args.text_gone, "gone": True}), args.json)
        else:
            output_result(CommandResult(success=False, error=f"Text '{args.text_gone}' still visible",
                                        error_code=ErrorCode.TIMEOUT, exit_code=5), args.json)
    else:
        output_result(CommandResult(success=False, error="No condition specified", exit_code=1), args.json)


register_command("wait", cmd_wait, "Wait for duration/text", "wait")
