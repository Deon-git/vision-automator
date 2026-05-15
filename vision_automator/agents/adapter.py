"""
Agent适配器 - 连接Agent和Automator执行实际操作
"""
from typing import Optional, Dict, Any
import time
from .base import VisionAgent, AgentAction, ActionType
from ..automator import Automator
from ..core.utils import human_delay


class AgentAdapter:
    """
    Agent适配器 - 将Agent的决策转换为实际操作
    """

    def __init__(self, bot: Automator, agent: Optional[VisionAgent] = None):
        self.bot = bot
        self.agent = agent

    def set_agent(self, agent: VisionAgent):
        """设置Agent"""
        self.agent = agent

    def execute_action(self, action: AgentAction) -> Any:
        """
        执行Agent决定的动作

        返回:
            动作执行结果
        """
        result = None

        if action.type == ActionType.CLICK:
            x = action.params.get("x")
            y = action.params.get("y")
            absolute = action.params.get("absolute", False)
            self.bot.click(x, y, absolute)

        elif action.type == ActionType.CLICK_TEXT:
            text = action.params.get("text")
            result = self.bot.click_text(text)

        elif action.type == ActionType.CLICK_TEMPLATE:
            template = action.params.get("template")
            threshold = action.params.get("threshold")
            result = self.bot.click_template(template, threshold)

        elif action.type == ActionType.TYPE:
            text = action.params.get("text")
            self.bot.type_text(text)

        elif action.type == ActionType.PRESS_KEY:
            key = action.params.get("key")
            self.bot.press_key(key)

        elif action.type == ActionType.WAIT:
            duration = action.params.get("duration", 1.0)
            time.sleep(duration)

        elif action.type == ActionType.OCR:
            result = self.bot.ocr_text()

        elif action.type == ActionType.CAPTURE:
            result = self.bot.capture()

        elif action.type == ActionType.SKILL:
            skill_name = action.params.get("name")
            skill_params = action.params.get("params", {})
            result = self._execute_skill(skill_name, skill_params)

        return result

    def _execute_skill(self, skill_name: str, params: Dict[str, Any]) -> Any:
        """执行Skill"""
        from ..skills import get_skill, SkillContext
        skill_cls = get_skill(skill_name)
        if skill_cls:
            ctx = SkillContext(self.bot)
            skill = skill_cls(ctx)
            return skill.execute(**params)
        return None

    def run_loop(self, max_steps: int = 10, step_delay: float = 1.0):
        """
        运行Agent主循环

        参数:
            max_steps: 最大执行步数
            step_delay: 每步之间的延迟
        """
        if self.agent is None:
            raise ValueError("No agent set")

        for step in range(max_steps):
            # 1. 观察
            screenshot = self.bot.capture()
            ocr_results = self.bot.ocr_text() if screenshot else []
            observation = self.agent.observe(screenshot, ocr_results)

            # 2. 决策
            action = self.agent.decide_action(observation)

            if action.type == ActionType.NONE:
                print("Agent decided to stop")
                break

            # 3. 执行
            print(f"Step {step + 1}: {action.type.value} - {action.reasoning}")
            result = self.execute_action(action)

            # 4. 记录
            self.agent.add_history(observation, action, result)

            human_delay(0.5, step_delay)
