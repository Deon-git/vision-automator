"""
键盘相关命令
"""
from . import register_command
from .base import CommandResult, output_result, get_bot_from_args
from vision_automator.core.utils import ErrorCode


def cmd_type(args):
    """type: 输入文字"""
    bot = get_bot_from_args(args)
    if getattr(args, 'clear', False):
        bot.key_combo('ctrl', 'a')
        bot.press_key('backspace')
        import time
        time.sleep(0.1)
    bot.type_text(args.text)
    output_result(CommandResult(success=True, data={"text": args.text, "cleared": getattr(args, 'clear', False)}), args.json)


def cmd_press_key(args):
    """press-key: 按键"""
    bot = get_bot_from_args(args)
    bot.press_key(args.key)
    output_result(CommandResult(success=True, data={"key": args.key}), args.json)


def cmd_key_combo(args):
    """key-combo: 组合键"""
    bot = get_bot_from_args(args)
    keys = args.keys.split('+')
    bot.key_combo(*keys)
    output_result(CommandResult(success=True, data={"keys": keys}), args.json)


def cmd_paste(args):
    """paste: 粘贴文本"""
    bot = get_bot_from_args(args)
    bot.paste_text(args.text)
    output_result(CommandResult(success=True, data={"text": args.text}), args.json)


register_command("type", cmd_type, "Type text", "keyboard")
register_command("press-key", cmd_press_key, "Press a key", "keyboard")
register_command("key-combo", cmd_key_combo, "Press key combination (ctrl+f)", "keyboard")
register_command("paste", cmd_paste, "Paste text via clipboard", "keyboard")
