
<div align="center">

# Vision Automator

**纯视觉自动化框架 · Modular & Low-Coupling**

[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![Platform: Windows/macOS/Linux](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-green.svg)](vision_automator/core/platform/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[English](#english) | [中文](#中文)

</div>

---

## English

A pure vision-based automation framework that controls GUI applications through screen capture, OCR, template matching, and human-like mouse/keyboard input. No UI Automation API required - works entirely by "watching" the screen.

### Features

- **Cross-Platform Support**: Windows (pywin32), macOS (pyobjc), Linux (xdotool)
- **Human-Like Mouse Movement**: Cubic Bezier curves with Ease Out easing and pixel-level jitter
- **Split Click Action**: Press → Random Delay (80-200ms) → Release → Post-click pause (50-150ms)
- **Multi-Scale Template Matching**: [0.8, 0.9, 1.0, 1.1, 1.2] scales for DPI adaptation
- **PaddleOCR + PaddleStructure**: OCR with layout analysis support
- **PicoDet Interface**: Icon/button detection model injection support
- **Extension System**: Register custom actions for any application
- **Agent Integration**: AI decision engine for autonomous workflows
- **CLI First**: Rich command-line interface for quick automation

### Architecture

```
vision-automator/
├── cli.py                                    # CLI Entry Point
├── vision_automator/
│   ├── automator.py                          # Main Automator class
│   ├── core/                                 # Core Layer (Low-Coupling)
│   │   ├── platform/                         # Platform Abstraction
│   │   │   ├── base.py                       # PlatformAdapter ABC
│   │   │   ├── windows.py                    # Windows (pywin32)
│   │   │   ├── macos.py                      # macOS (pyobjc)
│   │   │   └── linux.py                      # Linux (xdotool)
│   │   ├── screen.py                         # Screen Capture
│   │   ├── window.py                         # Window Management
│   │   ├── vision.py                         # Template Matching + PicoDet Interface
│   │   ├── ocr.py                            # OCR (PaddleOCR + PaddleStructure)
│   │   ├── input.py                          # Mouse/Keyboard (Bezier + Split Click)
│   │   ├── state.py                          # State Channel
│   │   └── utils.py                          # Utilities
│   ├── extension/                            # Extension Layer
│   │   ├── base.py                           # Extension Base Class
│   │   ├── registry.py                       # Extension Registry
│   │   ├── generic.py                        # Generic Extensions
│   │   └── wechat.py                         # WeChat Extensions
│   ├── agents/                               # Agent Layer
│   │   ├── base.py                           # Agent Base Class
│   │   ├── adapter.py                        # Agent Adapter
│   │   └── decide.py                         # AI Decision Engine
│   └── cli/                                  # CLI Commands
│       ├── capture.py, ocr_cmd.py, mouse_cmd.py, keyboard_cmd.py
│       ├── wait_cmd.py, window_cmd.py, action_cmd.py, domain_cmd.py
│       └── meta_cmd.py
└── examples/                                 # Examples
```

### Quick Start

#### Installation

```bash
# Base dependencies
pip install -r requirements.txt

# Optional: macOS platform support
pip install pyobjc

# Optional: Linux requires xdotool
sudo apt-get install xdotool  # Debian/Ubuntu
sudo dnf install xdotool      # Fedora
```

#### Python API

```python
from vision_automator import Automator

# Initialize with target window
bot = Automator(window_title="微信")

# Capture screen
screen = bot.capture()

# Click by text (OCR)
bot.click_text("搜索")

# Type text
bot.type_text("hello world")

# Press key
bot.press_key("enter")

# Click by template
# bot.click_template("search_button.png")

# Use extensions
result = bot.extension("wechat").send_message(contact="张三", message="Hello!")
```

#### CLI Usage

```bash
# Capture window
python cli.py capture --window "微信" --output screen.png

# OCR recognition
python cli.py ocr --image screen.png

# Click text
python cli.py click-text --text "搜索"

# Click template
python cli.py click-template --template search.png

# List available commands
python cli.py list-commands

# Use WeChat extension
python cli.py extension wechat send_message --contact "张三" --message "Hello!" --json
```

### Extending

#### Add New Platform

Inherit from `core.platform.base.PlatformAdapter`, implement abstract methods, then add to `core.platform.__init__.get_platform_adapter()`.

#### Add New Extension

```python
from vision_automator.extension import Extension, register_extension

class MyAppExtension(Extension):
    name = "myapp"

    def do_something(self, ctx, param):
        ctx.bot.click_text("Button")
        return ActionResult(success=True, data={"result": "done"})

    def get_actions(self):
        return {"do_something": self.do_something}

register_extension(MyAppExtension())
```

#### Integrate PicoDet

```python
from vision_automator.core.vision import VisionMatcher

class MyPicoDet:
    def detect(self, img, classes=None):
        # Returns: [{"class": "send", "bbox": (x1,y1,x2,y2), "center": (x,y), "confidence": 0.95}, ...]
        pass

matcher = VisionMatcher()
matcher.set_icon_detector(MyPicoDet())
loc = matcher.find_icon(screen_img, "send")
```

---

## 中文

一个纯视觉的自动化框架，通过屏幕截图、OCR、模板匹配和类人鼠标/键盘输入来控制 GUI 应用程序。不需要 UI Automation API——完全通过"观看"屏幕工作。

### 功能特性

- **跨平台支持**：Windows (pywin32)、macOS (pyobjc)、Linux (xdotool)
- **类人鼠标移动**：三次贝塞尔曲线 + Ease Out 缓动 + 像素级抖动
- **点击动作拆分**：按下 → 随机延迟(80-200ms) → 释放 → 点击后停顿(50-150ms)
- **多尺度模板匹配**：[0.8, 0.9, 1.0, 1.1, 1.2] 缩放，适应不同 DPI
- **PaddleOCR + PaddleStructure**：支持版面分析的 OCR
- **PicoDet 接口**：图标/按钮检测模型注入支持
- **扩展系统**：为任意应用注册自定义动作
- **Agent 集成**：用于自主工作流的 AI 决策引擎
- **CLI 优先**：丰富的命令行接口，快速自动化

### 项目架构

```
vision-automator/
├── cli.py                                    # CLI 入口
├── vision_automator/
│   ├── automator.py                          # 主 Automator 类
│   ├── core/                                 # 核心层（低耦合）
│   │   ├── platform/                         # 平台抽象
│   │   │   ├── base.py                       # PlatformAdapter 基类
│   │   │   ├── windows.py                    # Windows (pywin32)
│   │   │   ├── macos.py                      # macOS (pyobjc)
│   │   │   └── linux.py                      # Linux (xdotool)
│   │   ├── screen.py                         # 截图
│   │   ├── window.py                         # 窗口管理
│   │   ├── vision.py                         # 图像匹配 + PicoDet 接口
│   │   ├── ocr.py                            # OCR（PaddleOCR + PaddleStructure）
│   │   ├── input.py                          # 鼠标键盘（贝塞尔 + 拆分点击）
│   │   ├── state.py                          # 状态通道
│   │   └── utils.py                          # 工具函数
│   ├── extension/                            # 扩展层
│   │   ├── base.py                           # Extension 基类
│   │   ├── registry.py                       # 扩展注册
│   │   ├── generic.py                        # 通用扩展
│   │   └── wechat.py                         # 微信扩展
│   ├── agents/                               # Agent 层
│   │   ├── base.py                           # Agent 基类
│   │   ├── adapter.py                        # Agent 适配器
│   │   └── decide.py                         # AI 决策引擎
│   └── cli/                                  # CLI 命令
│       ├── capture.py, ocr_cmd.py, mouse_cmd.py, keyboard_cmd.py
│       ├── wait_cmd.py, window_cmd.py, action_cmd.py, domain_cmd.py
│       └── meta_cmd.py
└── examples/                                 # 示例
```

### 快速开始

#### 安装

```bash
# 基础依赖
pip install -r requirements.txt

# 可选：macOS 平台支持
pip install pyobjc

# 可选：Linux 需要 xdotool
sudo apt-get install xdotool  # Debian/Ubuntu
sudo dnf install xdotool      # Fedora
```

#### Python API

```python
from vision_automator import Automator

# 初始化，指定目标窗口
bot = Automator(window_title="微信")

# 截图
screen = bot.capture()

# 点击文字（OCR）
bot.click_text("搜索")

# 输入文本
bot.type_text("hello world")

# 按键
bot.press_key("enter")

# 点击模板
# bot.click_template("search_button.png")

# 使用扩展
result = bot.extension("wechat").send_message(contact="张三", message="Hello!")
```

#### CLI 使用

```bash
# 截图窗口
python cli.py capture --window "微信" --output screen.png

# OCR 识别
python cli.py ocr --image screen.png

# 点击文字
python cli.py click-text --text "搜索"

# 点击模板
python cli.py click-template --template search.png

# 列出可用命令
python cli.py list-commands

# 使用微信扩展
python cli.py extension wechat send_message --contact "张三" --message "Hello!" --json
```

### 扩展开发

#### 添加新平台

继承 `core.platform.base.PlatformAdapter`，实现所有抽象方法，然后添加到 `core.platform.__init__.get_platform_adapter()`。

#### 添加新扩展

```python
from vision_automator.extension import Extension, register_extension

class MyAppExtension(Extension):
    name = "myapp"

    def do_something(self, ctx, param):
        ctx.bot.click_text("按钮")
        return ActionResult(success=True, data={"result": "done"})

    def get_actions(self):
        return {"do_something": self.do_something}

register_extension(MyAppExtension())
```

#### 接入 PicoDet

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

---

## License / 许可证

MIT License - see [LICENSE](LICENSE) for details.

## Disclaimer / 免责声明

This project is for educational and research purposes only. Users are responsible for complying with the terms of service of the applications being automated.

本项目仅供教育和研究目的使用。使用者需自行遵守被自动化应用的服务条款。

