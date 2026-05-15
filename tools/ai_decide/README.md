# AI Decision Engine

独立模块，可复制到任何工程。截图+OCR → Claude大模型 → 返回下一步命令。

## 依赖

```bash
pip install opencv-python numpy
```

## 配置

自动发现，无需手动配置：

| 配置项 | 来源 |
|--------|------|
| API Key | 环境变量 `ANTHROPIC_API_KEY` |
| Model | `.claude/settings.json` → `model` 字段 → 自动映射到完整模型ID |
| Base URL | 环境变量 `ANTHROPIC_BASE_URL`（默认 api.anthropic.com） |

Model 别名映射：`opus` → `claude-opus-4-7`，`sonnet` → `claude-sonnet-4-6`，`haiku` → `claude-haiku-4-5`

## 用法

```python
from engine import AIDecision
import cv2

ai = AIDecision()

# 截图和OCR结果由调用方提供（任何来源）
screen = cv2.imread("screenshot.png")
ocr_texts = [
    {"text": "小目标", "center": [203, 697], "confidence": 1.0},
    {"text": "进入群聊", "center": [500, 400], "confidence": 0.98},
]

result = ai.decide(
    intent="找到小目标群聊并进入",
    screenshot=screen,
    ocr_texts=ocr_texts,
    history=["已点击联系人标签"]
)

# result:
# {
#   "analysis": "当前在群聊预览页，看到'进入群聊'按钮",
#   "next_action": "click-text --text \"进入群聊\" --window \"微信\"",
#   "reason": "需要点击进入群聊按钮才能开始聊天",
#   "is_done": False,
#   "confidence": 0.95
# }

if result.get("next_action"):
    print(f"建议执行: {result['next_action']}")
```

## 复制到其他工程

只需复制 `engine.py` 一个文件即可。
