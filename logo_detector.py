import cv2
import numpy as np
def detect_logo(image_path):

    image = cv2.imread(image_path)

    if image is None:
        return False

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    h, w = gray.shape

    area = h * w

    edges = cv2.Canny(
        gray,
        50,
        150
    )

    edge_pixels = cv2.countNonZero(
        edges
    )

    edge_density = (
        edge_pixels / area
    )

    aspect_ratio = (
        w / h
        if h > 0
        else 1
    )

    # Logo heuristics

    if (
        area < 150000
        and edge_density > 0.02
        and aspect_ratio < 8
    ):
        return True

    return False
def analyze_logo_change(
    source_crop,
    target_crop
):

    source = cv2.imread(source_crop)
    target = cv2.imread(target_crop)

    if source is None or target is None:

        return {
            "logo_change": False,
            "type": "No Logo Change"
        }

    target = cv2.resize(
        target,
        (
            source.shape[1],
            source.shape[0]
        )
    )

    diff = cv2.absdiff(
        source,
        target
    )

    score = np.mean(diff)

    print(
        f"LOGO_SCORE={score:.2f}"
    )

    if score > 25:

        return {
            "logo_change": True,
            "type": "Logo Replaced"
        }

    return {
        "logo_change": False,
        "type": "No Logo Change"
    }