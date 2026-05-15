"""
Agent基类 - 用于集成大语言模型实现智能决策
"""
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass
from enum import Enum


class ActionType(Enum):
    CLICK = "click"
    CLICK_TEXT = "click_text"
    CLICK_TEMPLATE = "click_template"
    TYPE = "type"
    PRESS_KEY = "press_key"
    CAPTURE = "capture"
    OCR = "ocr"
    WAIT = "wait"
    SKILL = "skill"
    NONE = "none"


@dataclass
class AgentAction:
    """Agent决定执行的动作"""
    type: ActionType
    params: Dict[str, Any]
    reasoning: str = ""


class VisionAgent:
    """
    视觉Agent基类

    子类需要实现 decide_action 方法，根据屏幕截图和OCR结果决定下一步操作
    """

    def __init__(self, system_prompt: Optional[str] = None):
        self.system_prompt = system_prompt or self._default_system_prompt()
        self.history: List[Dict[str, Any]] = []

    def _default_system_prompt(self) -> str:
        return """你是一个视觉自动化助手。根据屏幕画面和文字识别结果，决定下一步操作。"""

    def observe(self, screenshot: Any, ocr_results: List[Dict]) -> str:
        """
        将观察结果转换为提示词

        参数:
            screenshot: 截图图像
            ocr_results: OCR识别结果列表，每个元素包含box, text, confidence

        返回:
            观察结果的文本描述
        """
        texts = [r["text"] for r in ocr_results]
        return f"屏幕上可见的文字：{', '.join(texts)}"

    def decide_action(self, observation: str) -> AgentAction:
        """
        根据观察结果决定下一步操作

        参数:
            observation: 观察结果文本

        返回:
            AgentAction对象，包含动作类型和参数
        """
        raise NotImplementedError

    def add_history(self, observation: str, action: AgentAction, result: Any):
        """添加历史记录"""
        self.history.append({
            "observation": observation,
            "action": action.type.value,
            "params": action.params,
            "result": result
        })
