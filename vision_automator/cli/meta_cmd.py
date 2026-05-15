"""
元命令 - 列出命令、帮助等
"""
from . import register_command, list_commands, list_categories
from .base import CommandResult, output_result


def cmd_list_commands(args):
    """list-commands: 列出所有命令"""
    category = getattr(args, 'category', None)
    cmds = list_commands(category)

    lines = []
    for name, info in cmds:
        lines.append(f"  {name:20s} [{info['category']:10s}] {info['description']}")

    if not category:
        cats = list_categories()
        lines.append(f"\n  Categories: {', '.join(cats)}")

    result = CommandResult(success=True, data={
        "commands": [{"name": n, "category": i["category"], "description": i["description"]} for n, i in cmds],
        "count": len(cmds),
        "categories": list_categories()
    })
    output_result(result, args.json)


def cmd_command_help(args):
    """command-help: 查看命令详细帮助"""
    from . import get_command
    info = get_command(args.name)
    if info:
        result = CommandResult(success=True, data={
            "name": args.name,
            "category": info["category"],
            "description": info["description"]
        })
    else:
        result = CommandResult(success=False, error=f"Unknown command: {args.name}")
    output_result(result, args.json)


register_command("list-commands", cmd_list_commands, "List all CLI commands", "meta")
register_command("command-help", cmd_command_help, "Show command help", "meta")
