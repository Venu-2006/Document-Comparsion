# test_draw.py

import cv2
from ocr_word_diff import find_word_changes

img = cv2.imread(
    "screenshots/page_1_source_original.png"
)

changes = find_word_changes(
    "screenshots/page_1_source_original.png",
    "screenshots/page_1_target_original.png"
)

for change in changes:

    box = change["source_box"]

    x = box["x"]
    y = box["y"]
    w = box["w"]
    h = box["h"]

    cv2.rectangle(
        img,
        (x, y),
        (x + w, y + h),
        (0, 0, 255),
        3
    )

cv2.imwrite(
    "ocr_test.png",
    img
)

print("DONE")