"""Check if we're in a chat window - write UTF-8 to file"""
import sys; sys.path.insert(0, '.')
from vision_automator import Automator

bot = Automator(window_title="微信")
screen = bot.capture()
if screen is None:
    with open("check_result.txt", "w", encoding="utf-8") as f:
        f.write("No window")
    exit()

h, w = screen.shape[:2]
lines = []

top = screen[0:min(100, h), :]
r = bot.ocr.recognize_text(top)
lines.append("Top area (title bar):")
for x in r:
    lines.append(f"  [{x['text']}] conf={x['confidence']:.2f}")

bottom = screen[int(h*0.85):h, :]
r2 = bot.ocr.recognize_text(bottom)
lines.append("\nBottom area (input area):")
for x in r2:
    lines.append(f"  [{x['text']}] conf={x['confidence']:.2f}")

with open("check_result.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("Done - see check_result.txt")
