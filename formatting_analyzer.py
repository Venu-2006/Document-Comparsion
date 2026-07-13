import cv2
import numpy as np

import pytesseract

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)
def estimate_font_size(
    image_path
):

    image = cv2.imread(image_path)

    if image is None:
        return 0

    data = pytesseract.image_to_data(
        image,
        output_type=pytesseract.Output.DICT
    )

    heights = []

    for h, txt in zip(
        data["height"],
        data["text"]
    ):

        txt = txt.strip()

        if len(txt) > 1:
            heights.append(h)

    if len(heights) == 0:
        return 0

    return sum(heights) / len(heights)
def analyze_formatting(
    source_crop,
    target_crop
):

    source = cv2.imread(source_crop)

    target = cv2.imread(target_crop)

    if source is None or target is None:

        return {
            "formatting_change": False,
            "type": "Unable To Analyze",
            "confidence": 0
        }

    # Resize target to match source

    target = cv2.resize(
        target,
        (
            source.shape[1],
            source.shape[0]
        )
    )

    # Convert to grayscale

    gray_source = cv2.cvtColor(
        source,
        cv2.COLOR_BGR2GRAY
    )

    gray_target = cv2.cvtColor(
        target,
        cv2.COLOR_BGR2GRAY
    )

    # Remove white background

    _, mask_source = cv2.threshold(
        gray_source,
        240,
        255,
        cv2.THRESH_BINARY_INV
    )

    _, mask_target = cv2.threshold(
        gray_target,
        240,
        255,
        cv2.THRESH_BINARY_INV
    )

    # Extract only text pixels

    source_text_pixels = source[
        mask_source > 0
    ]
    target_text_pixels = target[
        mask_target > 0
    ]
    print(
    f"TEXT PIXELS SOURCE = {len(source_text_pixels)}"
)

    print(
        f"TEXT PIXELS TARGET = {len(target_text_pixels)}"
    )
    

    if (
        len(source_text_pixels) == 0
        or
        len(target_text_pixels) == 0
    ):

        return {
            "formatting_change": False,
            "type": "No Detectable Text",
            "confidence": 0
        }

    # Average color of text only

    source_mean = np.mean(
        source_text_pixels,
        axis=0
    )

    target_mean = np.mean(
        target_text_pixels,
        axis=0
    )

    # Color difference

    color_diff = np.linalg.norm(
        source_mean -
        target_mean
    )

    print(
        f"COLOR_DIFF = {color_diff:.2f}"
    )
    source_font = estimate_font_size(
        source_crop
    )

    target_font = estimate_font_size(
        target_crop
    )
    font_diff = (
        target_font -
        source_font
    )

    source_text = pytesseract.image_to_string(
        source
    ).strip()

    target_text = pytesseract.image_to_string(
        target
    ).strip()

    print("\n===================")
    print("SOURCE TEXT:")
    print(source_text)

    print("\nTARGET TEXT:")
    print(target_text)

    print(
        f"\nSOURCE_FONT={source_font:.2f}"
    )

    print(
        f"TARGET_FONT={target_font:.2f}"
    )

    # Decision

    changes = []

    if color_diff > 50:

        changes.append(
            "Font Color Changed"
        )

    if abs(font_diff) > 10:

        if font_diff > 0:

            changes.append(
                "Font Size Increased"
            )

        else:

            changes.append(
                "Font Size Reduced"
            )
    print(
        f"FONT_DIFF = {font_diff:.2f}"
    )
    if len(changes) > 0:

        return {
            "formatting_change": True,
            "type": ", ".join(changes),
            "confidence": 90
        }

    # ===== EXISTING RETURN =====

    return {
        "formatting_change": False,
        "type": "No Formatting Change",
        "confidence": 100
    }
# Standalone Test

if __name__ == "__main__":

    result = analyze_formatting(
        "screenshots/page_1_change_1_source.png",
        "screenshots/page_1_change_1_target.png"
    )

    print(result)