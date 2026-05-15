"""
窗口管理命令
"""
import json
from . import register_command
from .base import CommandResult, output_result, get_bot_from_args
from vision_automator import Automator
from vision_automator.core.utils import ErrorCode
from vision_automator.core.state import save_window_region


def cmd_window_info(args):
    """window-info: 获取窗口信息"""
    bot = get_bot_from_args(args)
    region = bot.window.get_window_region()
    if region:
        result = CommandResult(success=True, data={
            "found": True,
            "title": bot.window.window_title,
            "region": list(region),
            "left": region[0], "top": region[1],
            "width": region[2], "height": region[3]
        })
    else:
        result = CommandResult(success=False, error="Window not found",
                               error_code=ErrorCode.WINDOW_NOT_FOUND, exit_code=2)
    output_result(result, args.json if hasattr(args, 'json') else False)


def cmd_window_list(args):
    """window-list: 列出所有可见窗口"""
    import pygetwindow as gw
    windows = []
    for w in gw.getAllWindows():
        if w.title and w.title.strip():
            windows.append({
                "title": w.title,
                "left": w.left, "top": w.top,
                "width": w.width, "height": w.height,
                "visible": w.visible
            })
    result = CommandResult(success=True, data={"windows": windows, "count": len(windows)})
    output_result(result, args.json if hasattr(args, 'json') else False)


def cmd_window_activate(args):
    """window-activate: 激活窗口（同时保存窗口位置到状态通道）"""
    bot = get_bot_from_args(args)
    ok = bot.window.activate_window()
    if ok:
        # 激活后尝试获取窗口位置并保存
        region = bot.window.get_window_region()
        if region:
            bot._window_region = region
            bot._save_window_region()
    result = CommandResult(success=ok,
                           data={"activated": ok, "title": args.window},
                           error=None if ok else "Cannot activate")
    output_result(result, args.json if hasattr(args, 'json') else False)


register_command("window-info", cmd_window_info, "Get window information", "window")
register_command("window-list", cmd_window_list, "List all visible windows", "window")
register_command("window-activate", cmd_window_activate, "Activate a window", "window")

