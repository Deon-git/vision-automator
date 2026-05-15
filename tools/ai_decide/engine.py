"""
AI Decision Engine — 独立模块，可复制到任何工程

依赖: opencv-python, numpy, 无其他内部依赖

用法:
    from engine import AIDecision

    ai = AIDecision()
    # 自动发现配置: .claude/settings.json + 环境变量

    result = ai.decide(
        intent="找到小目标群聊并进入",
        screenshot=numpy_array,     # 截图 (BGR)
        ocr_texts=[{"text":"小目标", "center":[203,697]}],  # OCR结果
        history=["已点击联系人标签"]
    )
    print(result["next_action"])
    # -> "click-text --text \"小目标\" --window \"微信\""
"""

import json
import os
import sys
import base64
from typing import Optional, Dict, List, Any
from pathlib import Path

import cv2
import numpy as np


def _find_claude_config(start_dir: str = None) -> Optional[Dict]:
    """递归向上查找 .claude/settings.json"""
    d = Path(start_dir or os.getcwd()).resolve()
    for parent in [d] + list(d.parents):
        cfg = parent / ".claude" / "settings.json"
        if cfg.exists():
            with open(cfg, 'r', encoding='utf-8') as f:
                return json.load(f)
    return None


def _discover_api_config() -> Dict[str, Any]:
    """
    自动发现API配置，优先级:
    1. 环境变量 ANTHROPIC_API_KEY / ANTHROPIC_MODEL / ANTHROPIC_BASE_URL
    2. .claude/settings.json 中的 model 字段
    3. 默认值
    """
    settings = _find_claude_config() or {}

    model = (os.environ.get("ANTHROPIC_MODEL") or
             settings.get("model", "sonnet"))

    # model别名映射 (Claude Code settings.json 中的简称)
    MODEL_ALIASES = {
        "opus": "claude-opus-4-7",
        "sonnet": "claude-sonnet-4-6",
        "haiku": "claude-haiku-4-5",
    }
    model = MODEL_ALIASES.get(model, model)

    api_key = (os.environ.get("ANTHROPIC_API_KEY") or
               os.environ.get("CLAUDE_API_KEY") or
               os.environ.get("ANTHROPIC_AUTH_TOKEN"))

    base_url = os.environ.get("ANTHROPIC_BASE_URL", "https://api.anthropic.com")

    return {
        "model": model,
        "api_key": api_key,
        "base_url": base_url,
    }


SYSTEM_PROMPT = """你是一个自动化操作决策引擎。根据当前屏幕截图和OCR识别结果，决定下一步应该执行什么CLI操作。

返回格式必须是严格的JSON，不要有任何额外文字:
{
  "analysis": "对当前界面的简要分析（1句话）",
  "next_action": "下一步要执行的完整CLI命令",
  "reason": "为什么这样做",
  "is_done": false,
  "confidence": 0.9
}

可用的CLI命令模板:
- window-activate --window "标题"
- click-at --x N --y N --window "标题"
- click-text --text "文字" --window "标题"
- click-template --template path.png --window "标题"
- type --text "内容" --window "标题"
- press-key --key enter/esc/tab --window "标题"
- key-combo --keys ctrl+f --window "标题"
- scroll --direction up/down --amount N --window "标题"
- wait --duration N
- ocr --window "标题" --json
- capture --output path --window "标题"

重要规则:
1. 如果当前界面已经是目标状态，设置 is_done: true
2. 每次只返回一条命令，不要多步骤
3. 优先用 click-text 而不是 click-at（更鲁棒）
4. 如果看到"进入群聊"按钮，必须点击它
5. 点击无变化时尝试不同位置
6. 滚动前确保鼠标在正确区域（先用 move-to）"""


class AIDecision:
    """AI决策引擎 — 截图+OCR → 大模型 → 返回下一步命令"""

    def __init__(self, model: str = None, api_key: str = None, base_url: str = None):
        cfg = _discover_api_config()
        self.model = model or cfg["model"]
        self.api_key = api_key or cfg["api_key"]
        self.base_url = base_url or cfg["base_url"]

    @property
    def available(self) -> bool:
        return self.api_key is not None

    def _image_to_base64(self, img: np.ndarray) -> str:
        _, buf = cv2.imencode('.png', img)
        return base64.b64encode(buf).decode('utf-8')

    def _call_api(self, prompt: str, image: np.ndarray = None) -> Optional[str]:
        """调用Anthropic API，返回模型文本"""
        import urllib.request

        content = [{"type": "text", "text": prompt}]
        if image is not None:
            content.append({
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": "image/png",
                    "data": self._image_to_base64(image)
                }
            })

        body = json.dumps({
            "model": self.model,
            "max_tokens": 512,
            "system": SYSTEM_PROMPT,
            "messages": [{"role": "user", "content": content}]
        }).encode('utf-8')

        req = urllib.request.Request(f"{self.base_url}/v1/messages", data=body, headers={
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        })

        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            blocks = data.get("content", [])
            return "".join(b.get("text", "") for b in blocks if b.get("type") == "text")

    def _parse_json(self, text: str) -> Dict:
        """从模型输出中提取JSON"""
        if not text:
            return {"raw_response": "", "parse_error": True}

        # 找 ```json ... ``` 或 ``` ... ```
        if "```json" in text:
            s = text.index("```json") + 7
            e = text.index("```", s)
            text = text[s:e]
        elif "```" in text:
            s = text.index("```") + 3
            e = text.index("```", s)
            text = text[s:e]

        # 找平衡的 { }
        text = text.strip()
        if text and text[0] != '{':
            idx = text.find('{')
            if idx >= 0:
                text = text[idx:]

        depth = 0
        end = 0
        for i, ch in enumerate(text):
            if ch == '{':
                depth += 1
            elif ch == '}':
                depth -= 1
                if depth == 0:
                    end = i + 1
                    break

        if end > 0:
            text = text[:end]

        try:
            return json.loads(text)
        except Exception:
            return {"raw_response": text[:500], "parse_error": True}

    def decide(self,
               intent: str,
               screenshot: np.ndarray,
               ocr_texts: List[Dict],
               history: List[str] = None) -> Dict:
        """
        做一次决策

        Args:
            intent:  目标描述，如 "找到小目标群聊并进入"
            screenshot: numpy array (BGR)，当前屏幕截图
            ocr_texts: OCR结果列表，每项 {"text":"...", "center":[x,y], "confidence":0.9}
            history:  历史操作列表，如 ["已点击联系人标签", "已滚动到底"]

        Returns:
            {
                "analysis": "当前界面分析",
                "next_action": "click-text --text 小目标 --window 微信",
                "reason": "为什么",
                "is_done": False,
                "confidence": 1.0
            }
            或 {"error": "...", "is_done": False, "parse_error": True}
        """
        if not self.available:
            return {
                "error": "API key not configured",
                "hint": "Set ANTHROPIC_API_KEY environment variable",
                "is_done": False
            }

        # 构建OCR摘要
        ocr_lines = []
        for r in (ocr_texts or [])[:50]:
            text = r.get("text", "")
            conf = r.get("confidence", 0)
            center = r.get("center")
            if center:
                ocr_lines.append(f"  [{text}] pos=({center[0]},{center[1]}) conf={conf:.2f}")
            else:
                ocr_lines.append(f"  [{text}] conf={conf:.2f}")

        prompt = f"""目标：{intent}

当前屏幕OCR结果（共{len(ocr_texts or [])}条，显示前50条）：
{chr(10).join(ocr_lines)}

历史操作：
{chr(10).join(history or ['(无)'])}

请决定下一步操作。返回JSON。"""

        try:
            response_text = self._call_api(prompt, screenshot)
            result = self._parse_json(response_text)
            result.setdefault("is_done", False)
            return result
        except Exception as e:
            return {"error": str(e), "is_done": False}

