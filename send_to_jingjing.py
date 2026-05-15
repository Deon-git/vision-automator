"""
给联系人发消息 - OCR方案
"""
import sys
import os
import cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from vision_automator import Automator
from vision_automator.core import human_delay
from pynput.keyboard import Key, Controller as KController


def save_debug(img, name):
    cv2.imwrite(f"debug_{name}.png", img)


def send_message(contact_keyword: str, message: str):
    print(f"[Prepare] Send message, keyword: [{contact_keyword}]...")
    print("=" * 60)

    bot = Automator(window_title="微信")
    kb = KController()

    # Step 1: Capture
    print("\n[Step 1] Capturing WeChat window...")
    screen = bot.capture()
    if screen is None:
        print("   [FAIL] WeChat window not found")
        return False
    save_debug(screen, "1_wechat")
    print(f"   [OK] {screen.shape}")

    # Step 2: Ctrl+F open search
    print("\n[Step 2] Ctrl+F open search...")
    kb.press(Key.ctrl)
    kb.press('f')
    kb.release('f')
    kb.release(Key.ctrl)
    human_delay(0.5, 0.8)

    # Step 3: Type keyword
    print(f"\n[Step 3] Typing: {contact_keyword}")
    bot.type_text(contact_keyword)
    human_delay(1, 1.5)

    # Step 4: OCR to find contact in search results
    print(f"\n[Step 4] Finding [{contact_keyword}] in search results...")
    screen = bot.capture()
    save_debug(screen, "2_search")
    detected = bot.ocr_text()

    # Find matches, skipping search box area (Y < ~100)
    # Contact cards appear below "联系人" label, above "搜索网络结果"
    matches = []
    for r in detected:
        text = r["text"]
        cy = int((r["box"][0][1] + r["box"][2][1]) / 2)
        if contact_keyword in text:
            matches.append((cy, r))
            print(f"   Match: [{text}] Y={cy}")
        elif "联系人" == text.strip():
            print(f"   Marker: [联系人] Y={cy}")

    if not matches:
        print(f"   [FAIL] Contact not found")
        return False

    # Sort by Y, skip matches in search box area (Y < 100)
    matches.sort(key=lambda m: m[0])
    contact_matches = [m for m in matches if m[0] > 100]

    if contact_matches:
        found = contact_matches[0][1]
        print(f"   Selected: [{found['text']}] Y={found['box'][0][1]}")
    else:
        print(f"   [WARN] All matches in search box, trying first match")
        found = matches[0][1]
        print(f"   Selected: [{found['text']}]")

    # Step 5: Click contact (enters chat view)
    box = found["box"]
    cx = int((box[0][0] + box[2][0]) / 2)
    cy = int((box[0][1] + box[2][1]) / 2)
    print(f"\n[Step 5] Clicking contact at ({cx}, {cy})...")
    bot.click(cx, cy)
    # Wait for chat window to fully load
    human_delay(1, 1.5)

    # Step 6: Verify we are in chat view, then type message
    print(f"\n[Step 6] Typing message: {message}")
    screen = bot.capture()
    save_debug(screen, "3_chat")
    bot.type_text(message)
    human_delay(0.3, 0.6)

    # Step 7: Enter to send
    print("\n[Step 7] Sending...")
    bot.press_key("enter")
    human_delay(0.3, 0.5)

    print("\n[Done] Check WeChat to confirm!")
    return True


if __name__ == "__main__":
    contact = "张三"
    message = "这是一条自动发送的测试消息"

    print("=" * 60)
    print("WeChat Auto Message")
    print("=" * 60)
    print(f"Contact: {contact}")
    print(f"Message: {message}")
    print("\n[Note] Keep WeChat window visible!")
    input("Press Enter to start...")

    send_message(contact, message)
