"""
领域命令 - 软件专用操作
"""
from . import register_command
from .base import CommandResult, output_result, get_bot_from_args
from vision_automator.domain import get_domain, list_domains
from vision_automator.core.utils import ErrorCode


def _get_domain(args):
    bot = get_bot_from_args(args)
    return get_domain(args.domain_name, bot)


def cmd_domain(args):
    """domain: 执行领域操作"""
    domain = _get_domain(args)
    if domain is None:
        output_result(CommandResult(success=False, error=f"Unknown domain: {args.domain_name}",
                                    exit_code=1), args.json)
        return

    action = args.domain_action.replace('-', '_')
    method = getattr(domain, action, None)
    if method is None:
        output_result(CommandResult(success=False, error=f"Domain '{args.domain_name}' has no action '{action}'",
                                    exit_code=1), args.json)
        return

    import inspect
    sig = inspect.signature(method)
    kwargs = {}
    for param_name in ['keyword', 'contact', 'message', 'count']:
        val = getattr(args, param_name, None)
        if val is not None and param_name in sig.parameters:
            kwargs[param_name] = val

    result = method(**kwargs)
    output_result(CommandResult(
        success=result.success,
        data=result.data,
        error=result.error,
        error_code=result.error_code
    ), args.json)


def cmd_list_domains(args):
    """list-domains: 列出所有领域"""
    domains = list_domains()
    result = CommandResult(success=True, data={"domains": domains, "count": len(domains)})
    output_result(result, args.json)


register_command("domain", cmd_domain, "Execute domain-specific action", "domain")
register_command("list-domains", cmd_list_domains, "List available domains", "meta")
