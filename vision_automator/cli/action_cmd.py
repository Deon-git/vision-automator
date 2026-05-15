"""
组合动作命令
"""
from . import register_command
from .base import CommandResult, output_result, get_bot_from_args
from vision_automator.actions import get_action, list_actions
from vision_automator.actions.base import ActionContext
from vision_automator.core.utils import ErrorCode


def _get_ctx(args):
    bot = get_bot_from_args(args)
    return ActionContext(bot=bot, debug=getattr(args, 'debug', False))


def cmd_action(args):
    """action: 执行组合动作"""
    action_name = args.action_name
    func = get_action(action_name)
    if func is None:
        output_result(CommandResult(success=False, error=f"Unknown action: {action_name}",
                                    exit_code=1), args.json)
        return

    ctx = _get_ctx(args)
    import inspect
    sig = inspect.signature(func)
    kwargs = {"ctx": ctx}
    for param_name in ['keyword', 'contact', 'message', 'count', 'contact_keyword']:
        val = getattr(args, param_name, None)
        if val is None:
            val = getattr(args, 'text', None)  # fallback to --text
        if val is not None and param_name in sig.parameters:
            kwargs[param_name] = val

    result = func(**kwargs)
    output_result(CommandResult(
        success=result.success,
        data=result.data,
        error=result.error,
        error_code=result.error_code
    ), args.json)


def cmd_list_actions(args):
    """list-actions: 列出所有组合动作"""
    actions = list_actions()
    result = CommandResult(success=True, data={"actions": actions, "count": len(actions)})
    output_result(result, args.json)


register_command("action", cmd_action, "Execute a composite action", "action")
register_command("list-actions", cmd_list_actions, "List available actions", "meta")
