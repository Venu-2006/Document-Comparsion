import cv2
import numpy as np
def classify_visual_change(
    source_path,
    target_path
):
    source = cv2.imread(source_path)

    target = cv2.imread(target_path)

    if source is None or target is None:

        return {
            "type": "Visual Change",
            "confidence": 50
        }
    target = cv2.resize(
        target,
        (
            source.shape[1],
            source.shape[0]
        )
    )
    hist1 = cv2.calcHist(
        [source],
        [0, 1, 2],
        None,
        [8, 8, 8],
        [0, 256, 0, 256, 0, 256]
    )

    hist2 = cv2.calcHist(
        [target],
        [0, 1, 2],
        None,
        [8, 8, 8],
        [0, 256, 0, 256, 0, 256]
    )

    cv2.normalize(hist1, hist1)
    cv2.normalize(hist2, hist2)

    similarity = cv2.compareHist(
        hist1,
        hist2,
        cv2.HISTCMP_CORREL
    )
    gray1 = cv2.cvtColor(
        source,
        cv2.COLOR_BGR2GRAY
    )

    gray2 = cv2.cvtColor(
        target,
        cv2.COLOR_BGR2GRAY
    )

    edges1 = cv2.Canny(
        gray1,
        100,
        200
    )

    edges2 = cv2.Canny(
        gray2,
        100,
        200
    )

    edge_diff = np.mean(
        cv2.absdiff(
            edges1,
            edges2
        )
    )
    
    if similarity > 0.95 and edge_diff < 5:

        return {
            "type": "No Visual Change",
            "confidence": 0
        }

    if similarity < 0.30:

        return {
            "type": "Image Replacement",
            "confidence": 95
        }

    elif edge_diff > 40:

        return {
            "type": "Diagram Replacement",
            "confidence": 90
        }

    elif similarity < 0.70:

        return {
            "type": "Visual Modification",
            "confidence": 80
        }

    return {
        "type": "No Visual Change",
        "confidence": 0
    }