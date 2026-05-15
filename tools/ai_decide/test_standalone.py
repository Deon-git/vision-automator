"""测试独立版的AIDecision引擎"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from engine import AIDecision
from vision_automator import Automator

# 用 vision_automator 截图+OCR（实际使用时可以是任何来源）
bot = Automator(window_title="微信")
screen = bot.capture()
texts = bot.ocr_text()

print(f"截图: {screen.shape if screen is not None else 'FAILED'}")
print(f"OCR: {len(texts)} items")

# 独立引擎，只依赖 opencv + numpy
ai = AIDecision()
print(f"模型: {ai.model}")
print(f"API可用: {ai.available}")

if ai.available and screen is not None:
    result = ai.decide(
        intent="在微信联系人列表中找到小目标群聊并进入",
        screenshot=screen,
        ocr_texts=texts,
        history=["已点击联系人标签"]
    )
    print(f"\n决策结果:")
    print(f"  分析: {result.get('analysis')}")
    print(f"  下一步: {result.get('next_action')}")
    print(f"  原因: {result.get('reason')}")
    print(f"  置信度: {result.get('confidence')}")
    print(f"  完成: {result.get('is_done')}")
