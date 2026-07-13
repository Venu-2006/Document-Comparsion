import cv2
import numpy as np
def detect_table(image_path):

    image = cv2.imread(image_path)

    if image is None:

        return False

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    thresh = cv2.threshold(
        gray,
        150,
        255,
        cv2.THRESH_BINARY_INV
    )[1]

    horizontal_kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        (40, 1)
    )

    vertical_kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        (1, 40)
    )

    horizontal = cv2.morphologyEx(
        thresh,
        cv2.MORPH_OPEN,
        horizontal_kernel
    )

    vertical = cv2.morphologyEx(
        thresh,
        cv2.MORPH_OPEN,
        vertical_kernel
    )

    table_mask = cv2.add(
        horizontal,
        vertical
    )

    table_pixels = cv2.countNonZero(
            table_mask
        )

    print(
            f"TABLE_PIXELS={table_pixels}"
        )

    contours, _ = cv2.findContours(
            table_mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

    if len(contours) == 0:

            return {
                "pixels": table_pixels,
                "box": None
            }

    largest = max(
            contours,
            key=cv2.contourArea
        )

    x, y, w, h = cv2.boundingRect(
            largest
        )

    return {
            "pixels": table_pixels,
            "box": (x, y, w, h)
        }
def analyze_table_change(
    source_crop,
    target_crop
):

    source_table = detect_table(
        source_crop
    )

    target_table = detect_table(
        target_crop
    )

    source_pixels = source_table["pixels"]
    target_pixels = target_table["pixels"]

    if (
        source_pixels < 10000
        and
        target_pixels < 10000
    ):

        return {
            "table_change": False,
            "type": "No Table Change"
        }

    pixel_diff = abs(
        source_pixels
        -
        target_pixels
    )

    max_pixels = max(
        source_pixels,
        target_pixels
    )

    change_percent = (
        pixel_diff / max_pixels
        if max_pixels > 0
        else 0
    )

    print(
        f"TABLE_CHANGE={change_percent:.2%}"
    )

    if change_percent > 0.15:

        return {
            "table_change": True,
            "type": "Table Modified",
            "source_box": source_table["box"],
            "target_box": target_table["box"]
        }

    return {
        "table_change": False,
        "type": "No Table Change"
    }