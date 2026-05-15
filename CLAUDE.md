# Vision Automator 项目设计规范

## 核心原则（强制）

**模块化 · 低耦合** —— 贯穿整个项目的最高准则

### 具体要求

1. **单一职责**
   - 每个模块只负责一件事
   - 例如：screen.py 只管截图，不管其他

2. **独立可替换**
   - 各模块可单独使用
   - 替换某个模块不影响其他模块

3. **接口清晰**
   - 模块间通过简单的函数/类接口通信
   - 避免深层依赖

## 项目架构

```
vision-automator/
├── cli.py                          # CLI 入口（保持）
├── vision_automator/
│   ├── __init__.py
│   ├── automator.py                # 主整合类
│   │
│   ├── core/                       # 核心层（低耦合，可替换）
│   │   ├── __init__.py
│   │   ├── platform/               # 平台抽象层（新增）
│   │   │   ├── __init__.py
│   │   │   ├── base.py             # PlatformAdapter 基类
│   │   │   ├── windows.py          # Windows (pywin32)
│   │   │   ├── macos.py            # macOS (pyobjc)
│   │   │   └── linux.py            # Linux (xdotool)
│   │   ├── screen.py               # 截图
│   │   ├── window.py               # 窗口管理（调用 platform）
│   │   ├── vision.py               # 图像匹配（多尺度 + PicoDet接口）
│   │   ├── ocr.py                  # OCR（PaddleOCR + PaddleStructure）
│   │   ├── input.py                # 鼠标键盘（贝塞尔曲线 + 点击拆分）
│   │   ├── state.py                # 状态通道
│   │   └── utils.py                # 工具函数
│   │
│   ├── extension/                  # 扩展层（新增，替换 actions/domain/skills）
│   │   ├── __init__.py
│   │   ├── base.py                 # Extension 基类
│   │   ├── registry.py             # 扩展注册
│   │   ├── generic.py              # 通用扩展
│   │   └── wechat.py               # 微信扩展
│   │
│   ├── agents/                     # Agent 层
│   │   ├── __init__.py
│   │   ├── base.py                 # Agent 基类
│   │   ├── adapter.py              # Agent 适配器
│   │   └── decide.py               # AI 决策引擎（从 core/ 移动）
│   │
│   └── cli/                        # CLI 命令（从根目录 cli_commands/ 移动）
│       ├── __init__.py
│       ├── base.py
│       ├── capture.py
│       ├── ocr_cmd.py
│       ├── mouse_cmd.py
│       ├── keyboard_cmd.py
│       ├── wait_cmd.py
│       ├── window_cmd.py
│       ├── action_cmd.py
│       ├── domain_cmd.py
│       ├── decide_cmd.py
│       └── meta_cmd.py
│
└── tools/
    └── ai_decide/                  # 独立 AI decide 模块（保持）
```

## 核心模块说明

| 模块 | 职责 | 可替换性 |
|------|------|----------|
| core/platform/* | 跨平台窗口管理 | 通过 PlatformAdapter 替换 |
| core/screen.py | 截图 | 可换成其他截图库 |
| core/window.py | 窗口管理 | 依赖 platform 层 |
| core/vision.py | 图像匹配 | 多尺度匹配 + PicoDet 接口 |
| core/ocr.py | 文字识别 | PaddleOCR + PaddleStructure 版面分析 |
| core/input.py | 鼠标键盘 | 贝塞尔曲线移动 + 点击动作拆分 |

## 新增功能说明

### 1. 贝塞尔曲线鼠标移动
- 使用三次贝塞尔曲线 + Ease Out 缓动
- 像素级抖动，模拟真人操作
- 反检测能力大幅提升

### 2. 点击动作拆分
- 按下 → 随机延迟(80-200ms) → 释放 → 点击后停顿(50-150ms)
- 仿物理按压，更自然

### 3. 多尺度模板匹配
- 支持 [0.8, 0.9, 1.0, 1.1, 1.2] 缩放
- 自动适配不同 DPI 和窗口大小

### 4. PicoDet 图标检测接口
- 预留 detector 接口
- 可接入 PicoDet 或其他目标检测模型

### 5. PaddleStructure 版面分析
- 识别文本区域、标题、图片、表格等
- OCR + 版面结构理解

### 6. 跨平台支持
- Windows: pywin32
- macOS: pyobjc
- Linux: xdotool
- 通过 PlatformAdapter 统一接口

## CLI 调用

```bash
# 截图
python cli.py capture --output screen.png

# OCR识别
python cli.py ocr --image screen.png

# 点击文字
python cli.py click-text --text "搜索"

# 点击模板
python cli.py click-template --template search.png

# AI 决策
python cli.py decide --intent "找到小目标群聊并进入" --window "微信"
```

## Python API

```python
from vision_automator import Automator

bot = Automator(window_title="微信")
bot.click_text("搜索")
bot.type_text("hello")
bot.press_key("enter")
```

## 扩展指南

### 添加新的平台支持

继承 `core.platform.base.PlatformAdapter`，实现所有抽象方法，然后在 `core.platform.__init__.get_platform_adapter()` 中添加判断。

### 添加新的扩展

继承 `extension.base.Extension`，实现 `get_actions()` 方法，然后调用 `register_extension()` 注册。

### 接入 PicoDet

```python
from vision_automator.core.vision import VisionMatcher

class MyPicoDet:
    def detect(self, img, classes=None):
        # 返回格式: [{"class": "send", "bbox": (x1,y1,x2,y2), "center": (x,y), "confidence": 0.95}, ...]
        pass

matcher = VisionMatcher()
matcher.set_icon_detector(MyPicoDet())
loc = matcher.find_icon(screen_img, "send")
```
