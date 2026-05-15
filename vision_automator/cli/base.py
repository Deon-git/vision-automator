"""
命令处理器基类
"""
import sys
import json
from dataclasses import dataclass, field
from typing import Any, Optional
from vision_automator import Automator


def get_bot_from_args(args):
    """从 args 创建 Automator，自动处理 state_path"""
    window_title = getattr(args, 'window', '微信')
    state_path = getattr(args, 'state_path', None)
    return Automator(window_title=window_title, state_path=state_path)


@dataclass
class CommandResult:
    """命令执行结果"""
    success: bool
    data: Any = None
    error: Optional[str] = None
    error_code: Optional[str] = None
    exit_code: int = 0

    def to_dict(self) -> dict:
        return {
            "success": self.success,
            "data": self.data,
            "error": self.error,
            "error_code": self.error_code
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)


def output_result(result: CommandResult, as_json: bool = False):
    """统一输出"""
    if as_json:
        print(result.to_json())
    else:
        if result.success:
            if result.data is not None:
                if isinstance(result.data, dict):
                    for k, v in result.data.items():
                        print(f"  {k}: {v}")
                elif isinstance(result.data, list):
                    for item in result.data:
                        print(f"  - {item}")
                else:
                    print(f"  {result.data}")
            print("  [OK]")
        else:
            print(f"  [ERROR] {result.error or 'Unknown error'}")
    sys.exit(result.exit_code)
