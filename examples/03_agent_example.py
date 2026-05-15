"""
示例3：简单Agent示例

这是一个演示如何实现自定义Agent的框架。
实际使用时，需要接入大语言模型API（如Claude/OpenAI/豆包）
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vision_automator import Automator
from vision_automator.agents import VisionAgent, AgentAction, ActionType, AgentAdapter


class SimpleAgent(VisionAgent):
    """
    简单Agent示例 - 一个规则型Agent，不是真正的AI

    实际项目中，这里应该调用大语言模型API
    """

    def __init__(self):
        super().__init__("你是一个微信自动化助手")
        self.step = 0

    def observe(self, screenshot, ocr_results):
        """观察屏幕，提取信息"""
        texts = [r["text"] for r in ocr_results]
        return f"屏幕文字：{', '.join(texts[:10])}"

    def decide_action(self, observation):
        """
        根据观察决定动作

        注意：这只是一个示例规则，实际应该调用大语言模型
        """
        self.step += 1

        if self.step == 1:
            return AgentAction(
                type=ActionType.WAIT,
                params={"duration": 1},
                reasoning="等待中..."
            )

        # 示例：执行3步后停止
        if self.step > 3:
            return AgentAction(
                type=ActionType.NONE,
                params={},
                reasoning="停止"
            )

        return AgentAction(
            type=ActionType.WAIT,
            params={"duration": 0.5},
            reasoning=f"步骤 {self.step}"
        )


def main():
    print("Agent示例")
    print("=" * 50)

    # 初始化
    bot = Automator(window_title="微信")
    agent = SimpleAgent()
    adapter = AgentAdapter(bot, agent)

    print("\n提示：这只是一个框架示例")
    print("实际使用时，需要在 decide_action 中接入大语言模型API")
    print("例如Claude、OpenAI、豆包等")

    # 运行（注释掉避免实际执行）
    # adapter.run_loop(max_steps=5)


if __name__ == "__main__":
    main()
