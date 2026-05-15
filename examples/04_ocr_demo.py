"""
示例4：OCR文字识别演示
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def check_ocr():
    """检查OCR是否可用"""
    try:
        import easyocr
        print("✓ EasyOCR已安装")
        return True
    except ImportError:
        print("✗ EasyOCR未安装")
        print("请运行: pip install EasyOCR")
        return False


def main():
    print("OCR文字识别演示")
    print("=" * 50)

    if not check_ocr():
        return

    from vision_automator import Automator

    # 初始化
    bot = Automator(window_title="微信")

    # 检查OCR
    if bot.ocr is None:
        print("\nOCR不可用")
        return

    print("\nOCR引擎已初始化")

    # 截图并识别
    print("\n1. 截取窗口并识别文字...")
    screen = bot.capture()
    if screen is None:
        print("   未找到窗口")
        return

    results = bot.ocr_text()
    print(f"   识别到 {len(results)} 个文字区域:")
    for r in results[:10]:  # 只显示前10个
        print(f"   - {r['text']} (conf: {r['confidence']:.2f})")

    # 查找指定文字位置
    print("\n2. 查找文字位置...")
    print("   (需要先有截图才能演示)")
    # pos = bot.find_text("搜索")
    # if pos:
    #     print(f"   找到位置: {pos}")
    #     bot.click_text("搜索")


if __name__ == "__main__":
    main()
