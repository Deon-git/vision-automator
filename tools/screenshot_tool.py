"""
简单截图工具 - 截取窗口或全屏，保存为图片
"""
import sys
import os
import argparse
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2
from vision_automator import Automator


def main():
    parser = argparse.ArgumentParser(description="Screenshot Tool")
    parser.add_argument("--window", "-w", default="微信", help="Window title")
    parser.add_argument("--output", "-o", default="screenshot.png", help="Output file")
    parser.add_argument("--full", action="store_true", help="Capture full screen")

    args = parser.parse_args()

    bot = Automator(window_title=args.window)

    if args.full:
        print("Capturing full screen...")
        img = bot.capture_full()
    else:
        print(f"Capturing window: {args.window}...")
        img = bot.capture()

    if img is not None:
        cv2.imwrite(args.output, img)
        print(f"Saved: {args.output}")
    else:
        print("Failed to capture")


if __name__ == "__main__":
    main()
