"""
示例1：基础使用
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vision_automator import Automator


def main():
    print("基础使用示例")
    print("=" * 50)

    # 初始化自动化器
    bot = Automator(window_title="微信")

    # 截取窗口画面
    print("\n1. 截取窗口...")
    screen = bot.capture()
    if screen is not None:
        print(f"   成功，画面尺寸: {screen.shape}")
    else:
        print("   未找到窗口")
        return

    # 获取鼠标位置
    print("\n2. 获取鼠标位置...")
    pos = bot.input.get_mouse_position()
    print(f"   当前位置: {pos}")

    # 点击位置（相对窗口坐标）
    # bot.click(100, 100)

    # 输入文本
    # bot.type_text("hello")

    # 按键
    # bot.press_key("enter")


if __name__ == "__main__":
    main()
