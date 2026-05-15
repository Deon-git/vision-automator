# Vision Automator 快速开始

## 安装依赖

```bash
# 基础依赖（必须）
pip install opencv-python numpy mss pynput pygetwindow Pillow pywin32

# OCR依赖（可选）
pip install EasyOCR
```

## 验证安装

```bash
# 运行基础示例
python examples/01_basic_usage.py

# 使用CLI
python cli.py capture --window "微信" --output test.png
python cli.py list-skills
```

## 快速使用

### 1. Python API

```python
from vision_automator import Automator

bot = Automator(window_title="微信")

# 点击文字（需要OCR）
# bot.click_text("搜索")

# 输入文本
# bot.type_text("你好")

# 按回车
# bot.press_key("enter")
```

### 2. CLI命令

```bash
# 截图
python cli.py capture --output screen.png

# 列出Skill
python cli.py list-skills

# 执行Skill
python cli.py skill --name wechat_send --params '{"contact": "xxx", "message": "hi"}'
```

### 3. 开发自定义Skill

```python
from vision_automator.skills import Skill, register_skill

@register_skill("my_skill")
class MySkill(Skill):
    name = "my_skill"
    description = "我的技能"

    def execute(self, param1: str = ""):
        self.bot.click_text("搜索")
        self.bot.type_text(param1)
```

## 项目结构

```
vision-automator/
├── cli.py                      # CLI入口
├── vision_automator/
│   ├── automator.py            # 主整合类
│   ├── core/                   # 核心模块
│   ├── skills/                 # Skill插件
│   └── agents/                 # Agent接口
├── examples/                   # 示例
├── tools/                      # 工具
└── .claude/settings.json       # 权限配置
```
