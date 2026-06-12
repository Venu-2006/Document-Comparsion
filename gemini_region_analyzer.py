import cv2
from skimage.metrics import structural_similarity as ssim


def analyze_region(
    source_image,
    target_image
):

    try:

        img1 = cv2.imread(source_image)
        img2 = cv2.imread(target_image)

        if img1 is None or img2 is None:

            return """
Type: Visual Change

Description:
Unable to read image region.


"""

        gray1 = cv2.cvtColor(
            img1,
            cv2.COLOR_BGR2GRAY
        )

        gray2 = cv2.cvtColor(
            img2,
            cv2.COLOR_BGR2GRAY
        )

        score, _ = ssim(
            gray1,
            gray2,
            full=True
        )

        print(
            f"Region SSIM Score: {score}"
        )

        if score < 0.50:

            return """
Type: Image Modified

Description:
Major visual difference detected.


"""

        elif score < 0.80:

            return """
Type: Layout Reflow

Description:
Moderate visual difference detected.


"""

        else:

            return """
Type: Formatting Change

Description:
Minor visual difference detected.


"""

    except Exception as e:

        return f"""
Type: Visual Change

Description:
Visual comparison fallback triggered.

Error:
{str(e)}


"""