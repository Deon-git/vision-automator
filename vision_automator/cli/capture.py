"""
截图命令
"""
from . import register_command
from .base import CommandResult, output_result, get_bot_from_args
from vision_automator.core.utils import ErrorCode


def cmd_capture(args):
    """capture: 截图"""
    bot = get_bot_from_args(args)

    if getattr(args, 'full', False):
        img = bot.capture_full()
        region = None
    else:
        img = bot.capture()
        region = bot.window_region

    if img is None:
        output_result(CommandResult(success=False, error="Window not found",
                                    error_code=ErrorCode.WINDOW_NOT_FOUND, exit_code=2), args.json)
        return

    import cv2
    output_path = getattr(args, 'output', 'screenshot.png')
    cv2.imwrite(output_path, img)

    data = {
        "file": output_path,
        "shape": list(img.shape),
        "width": img.shape[1],
        "height": img.shape[0]
    }
    if region:
        data["window_region"] = list(region)

    output_result(CommandResult(success=True, data=data), args.json)


register_command("capture", cmd_capture, "Capture screenshot", "capture")
