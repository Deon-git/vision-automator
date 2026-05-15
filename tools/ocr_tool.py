"""
OCR工具 - 可视化OCR识别结果
"""
import sys
import os
import cv2
import argparse
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def visualize_ocr(image_path, output_path="ocr_result.png"):
    """可视化OCR结果"""
    # 导入在这里，避免安装EasyOCR之前报错
    try:
        import easyocr
        import numpy as np
    except ImportError:
        print("EasyOCR not installed")
        return

    img = cv2.imread(image_path)
    if img is None:
        print(f"Cannot read image: {image_path}")
        return

    print("Initializing OCR...")
    reader = easyocr.Reader(['ch_sim', 'en'], gpu=False)

    print("Recognizing...")
    results = reader.readtext(img)

    print(f"Found {len(results)} text regions")

    # 绘制结果
    vis_img = img.copy()
    for box, text, confidence in results:
        # 转换坐标
        box = np.array(box, dtype=np.int32)
        cv2.polylines(vis_img, [box], True, (0, 255, 0), 2)
        # 绘制文字
        cv2.putText(vis_img, f"{text} ({confidence:.2f})",
                   (box[0][0], box[0][1] - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        print(f"  {text} (conf: {confidence:.2f})")

    cv2.imwrite(output_path, vis_img)
    print(f"Saved visualization: {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="OCR Visualization Tool")
    parser.add_argument("--image", "-i", required=True, help="Input image")
    parser.add_argument("--output", "-o", default="ocr_result.png", help="Output image")
    args = parser.parse_args()
    visualize_ocr(args.image, args.output)
