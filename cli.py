"""
Vision Automator CLI
模块化 · 低耦合 · 易扩展
"""
import sys
import os
import argparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Fix Windows PowerShell GBK encoding -> UTF-8
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass


def create_parser():
    p = argparse.ArgumentParser(
        prog="vision-automator",
        description="Pure visual automation framework"
    )

    # 全局参数（仅用于 help 显示，实际在 main() 手动解析）
    p.add_argument("--json", action="store_true", help="Output JSON format")
    p.add_argument("--debug", action="store_true", help="Debug mode")
    p.add_argument("--state", help="Path to state file (for sharing context between commands)")
    p.add_argument("--no-state", action="store_true", help="Disable state channel")

    subs = p.add_subparsers(dest="command", help="Available commands")

    # === Window ===
    wi = subs.add_parser("window-info", help="Get window information")
    wi.add_argument("--window", "-w", default="微信")

    subs.add_parser("window-list", help="List all visible windows")

    wa = subs.add_parser("window-activate", help="Activate a window")
    wa.add_argument("--window", "-w", default="微信")

    # === Capture ===
    cap = subs.add_parser("capture", help="Capture screenshot")
    cap.add_argument("--output", "-o", default="screenshot.png")
    cap.add_argument("--window", "-w", default="微信")
    cap.add_argument("--full", action="store_true", help="Full screen")

    # === OCR ===
    ocr = subs.add_parser("ocr", help="OCR recognize text")
    ocr.add_argument("--window", "-w", default="微信")
    ocr.add_argument("--image", "-i", default=None, help="Image file instead of window")

    ft = subs.add_parser("find-text", help="Find text position (no click)")
    ft.add_argument("--text", "-t", required=True)
    ft.add_argument("--window", "-w", default="微信")
    ft.add_argument("--threshold", type=float, default=0.5)

    rr = subs.add_parser("read-region", help="OCR a specific region")
    rr.add_argument("--x1", type=int, required=True)
    rr.add_argument("--y1", type=int, required=True)
    rr.add_argument("--x2", type=int, required=True)
    rr.add_argument("--y2", type=int, required=True)
    rr.add_argument("--window", "-w", default="微信")

    # === Mouse ===
    ca = subs.add_parser("click-at", help="Click at coordinates")
    ca.add_argument("--x", type=int, required=True)
    ca.add_argument("--y", type=int, required=True)
    ca.add_argument("--window", "-w", default="微信")
    ca.add_argument("--absolute", action="store_true")

    ct = subs.add_parser("click-text", help="Click on text")
    ct.add_argument("--text", "-t", required=True)
    ct.add_argument("--window", "-w", default="微信")
    ct.add_argument("--threshold", type=float, default=0.5)
    ct.add_argument("--index", type=int, default=0)

    ctm = subs.add_parser("click-template", help="Click on template match")
    ctm.add_argument("--template", "-t", required=True)
    ctm.add_argument("--window", "-w", default="微信")
    ctm.add_argument("--threshold", type=float, default=0.7)

    mt = subs.add_parser("move-to", help="Move mouse")
    mt.add_argument("--x", type=int, required=True)
    mt.add_argument("--y", type=int, required=True)
    mt.add_argument("--window", "-w", default="微信")
    mt.add_argument("--absolute", action="store_true")

    sc = subs.add_parser("scroll", help="Mouse scroll")
    sc.add_argument("--direction", "-d", default="down", choices=["up", "down"])
    sc.add_argument("--amount", "-n", type=int, default=3)
    sc.add_argument("--window", "-w", default="微信")

    # === Keyboard ===
    ty = subs.add_parser("type", help="Type text")
    ty.add_argument("--text", "-t", required=True)
    ty.add_argument("--window", "-w", default="微信")
    ty.add_argument("--clear", action="store_true")

    pk = subs.add_parser("press-key", help="Press a key")
    pk.add_argument("--key", "-k", required=True, help="enter, esc, tab, space, backspace, shift, ctrl, alt")
    pk.add_argument("--window", "-w", default="微信")

    kc = subs.add_parser("key-combo", help="Key combination (e.g. ctrl+f)")
    kc.add_argument("--keys", "-k", required=True, help="Like 'ctrl+f'")
    kc.add_argument("--window", "-w", default="微信")

    ps = subs.add_parser("paste", help="Paste text via clipboard")
    ps.add_argument("--text", "-t", required=True)
    ps.add_argument("--window", "-w", default="微信")

    # === Wait ===
    wt = subs.add_parser("wait", help="Wait for duration or text")
    wt.add_argument("--duration", "-d", type=float, default=None, help="Seconds to wait")
    wt.add_argument("--text-visible", default=None, help="Wait for text to appear")
    wt.add_argument("--text-gone", default=None, help="Wait for text to disappear")
    wt.add_argument("--timeout", type=float, default=10, help="Max wait seconds")
    wt.add_argument("--window", "-w", default="微信")

    # === Actions ===
    act = subs.add_parser("action", help="Execute composite action")
    act.add_argument("action_name", help="Action name: search, send_message, read_chat_messages, reply, etc.")
    act.add_argument("--text", "-t", default=None)
    act.add_argument("--keyword", "-k", default=None)
    act.add_argument("--contact", "-c", default=None)
    act.add_argument("--message", "-m", default=None)
    act.add_argument("--count", "-n", type=int, default=5)
    act.add_argument("--window", "-w", default="微信")

    subs.add_parser("list-actions", help="List all composite actions")

    # === Domain ===
    dom = subs.add_parser("domain", help="Execute domain-specific action")
    dom.add_argument("domain_name", help="Domain: wechat, etc.")
    dom.add_argument("domain_action", help="Action: send_message, read_messages, etc.")
    dom.add_argument("--keyword", "-k", default=None)
    dom.add_argument("--contact", "-c", default=None)
    dom.add_argument("--message", "-m", default=None)
    dom.add_argument("--count", "-n", type=int, default=5)
    dom.add_argument("--window", "-w", default="微信")

    subs.add_parser("list-domains", help="List all domains")

    # === Decide ===
    dec = subs.add_parser("decide", help="AI decision: analyze screen and suggest next command")
    dec.add_argument("--intent", "-i", required=True, help="Your goal, e.g. '找到小目标群聊并进入'")
    dec.add_argument("--history", "-H", default=None, help="Previous actions as JSON array")
    dec.add_argument("--window", "-w", default="微信")

    # === Meta ===
    lc = subs.add_parser("list-commands", help="List all commands")
    lc.add_argument("--category", "-c", default=None)

    ch = subs.add_parser("command-help", help="Command help")
    ch.add_argument("--name", "-n", required=True)

    return p


def main():
    parser = create_parser()

    # Handle global flags before subcommand (argparse quirk)
    json_output = '--json' in sys.argv
    debug_mode = '--debug' in sys.argv
    no_state = '--no-state' in sys.argv

    # Extract --state value
    state_path = None
    argv_filtered = []
    i = 0
    while i < len(sys.argv):
        a = sys.argv[i]
        if a == '--state' and i + 1 < len(sys.argv):
            state_path = sys.argv[i + 1]
            i += 2
        elif a not in ('--json', '--debug', '--no-state'):
            argv_filtered.append(a)
            i += 1
        else:
            i += 1
    sys.argv = argv_filtered

    args = parser.parse_args()

    # Inject flags
    args.json = json_output
    args.debug = debug_mode
    args.no_state = no_state
    args.state_path = state_path if not no_state else "__NO_STATE__"

    if not args.command:
        parser.print_help()
        return

    from vision_automator.cli import get_command
    info = get_command(args.command)
    if info:
        info["handler"](args)
    else:
        print(f"Unknown command: {args.command}")
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
