"""
智能决策命令 - 截图+OCR → 大模型决策 → 返回下一步命令
"""
import json
from . import register_command
from .base import CommandResult, output_result, get_bot_from_args
from vision_automator.agents.decide import make_decision
from vision_automator.core.utils import ErrorCode


def cmd_decide(args):
    """decide: 智能决策下一步操作"""
    bot = get_bot_from_args(args)

    intent = getattr(args, 'intent', '')
    if not intent:
        output_result(CommandResult(
            success=False, error="--intent is required",
            error_code=ErrorCode.PARAM_ERROR, exit_code=1
        ), args.json)
        return

    history = []
    if getattr(args, 'history', None):
        try:
            history = json.loads(args.history)
        except json.JSONDecodeError:
            history = [args.history]

    result = make_decision(bot, intent, history)

    if result.get("api_unavailable"):
        # API不可用，返回完整上下文给调用方做决策
        output_result(CommandResult(
            success=True,
            data={
                "mode": "context_only",
                "hint": "API key未配置，请根据以下信息做决策",
                "intent": intent,
                "ocr_texts": result.get("ocr_texts", []),
                "prompt": result.get("prompt", ""),
                "available_commands": [
                    "click-at --x N --y N", "click-text --text X",
                    "type --text X", "press-key --key X",
                    "key-combo --keys X", "scroll --direction X --amount N",
                    "wait --duration N", "ocr", "capture",
                    "window-activate", "window-info", "window-list"
                ]
            }
        ), args.json)
        return

    if result.get("error"):
        output_result(CommandResult(
            success=False, error=result["error"],
            error_code=ErrorCode.UNKNOWN_ERROR, exit_code=1
        ), args.json)
        return

    output_result(CommandResult(success=True, data=result), args.json)


register_command("decide", cmd_decide, "AI decision: analyze screen and suggest next command", "meta")

