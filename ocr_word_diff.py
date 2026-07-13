import pytesseract
import cv2
import difflib


def get_words(image_path):

    image = cv2.imread(image_path)

    data = pytesseract.image_to_data(
        image,
        output_type=pytesseract.Output.DICT
    )

    words = []

    for i, text in enumerate(data["text"]):

        text = text.strip()

        if len(text) > 0:

            words.append({
                "text": text,
                "x": data["left"][i],
                "y": data["top"][i],
                "w": data["width"][i],
                "h": data["height"][i]
            })

    return words


def is_ocr_noise(old_word, new_word):

    common_errors = [
        ("f", "l"),
        ("f", "I"),
        ("i", "l"),
        ("o", "0"),
        ("O", "0"),
        ("rn", "m"),
        ("cl", "d"),
        ("vv", "w")
    ]

    o = old_word.lower()
    n = new_word.lower()

    for a, b in common_errors:

        if o.replace(a, b) == n:
            return True

        if n.replace(a, b) == o:
            return True

    return False


def is_real_change(old_word, new_word):

    # Numeric changes are always important
    if old_word.isdigit() and new_word.isdigit():

        print(
            f"NUMERIC CHANGE: {old_word} -> {new_word}"
        )

        return old_word != new_word

    # OCR mistakes
    if is_ocr_noise(old_word, new_word):

        print(
            f"OCR NOISE: {old_word} -> {new_word}"
        )

        return False

    similarity = difflib.SequenceMatcher(
        None,
        old_word.lower(),
        new_word.lower()
    ).ratio()

    print(
        f"SIMILARITY: {old_word} -> {new_word} = {similarity:.2f}"
    )

    result = similarity < 0.60

    print(
        f"REAL_CHANGE={result}"
    )

    return result


def find_word_changes(
    source_img,
    target_img
):

    source_words = get_words(source_img)
    target_words = get_words(target_img)

    source_texts = [
        w["text"]
        for w in source_words
    ]

    target_texts = [
        w["text"]
        for w in target_words
    ]

    print("\nSOURCE FIRST 50 WORDS")
    print(source_texts[:50])

    print("\nTARGET FIRST 50 WORDS")
    print(target_texts[:50])

    matcher = difflib.SequenceMatcher(
        None,
        source_texts,
        target_texts
    )

    filtered_changes = []

    print("\nOPCODES:")

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():

        print(tag, i1, i2, j1, j2)

        if tag != "replace":
            continue

        old_words = source_texts[i1:i2]
        new_words = target_texts[j1:j2]

        print(
            f"\nREPLACE: {old_words} -> {new_words}"
        )

        # -----------------------------
        # NUMERIC CHANGE
        # -----------------------------

        if (
            len(old_words) == 1
            and len(new_words) == 1
            and old_words[0].isdigit()
            and new_words[0].isdigit()
        ):

            filtered_changes.append({

                "old": old_words[0],
                "new": new_words[0],

                "source_box": {
                    "x": source_words[i1]["x"],
                    "y": source_words[i1]["y"],
                    "w": source_words[i1]["w"],
                    "h": source_words[i1]["h"]
                },

                "target_box": {
                    "x": target_words[j1]["x"],
                    "y": target_words[j1]["y"],
                    "w": target_words[j1]["w"],
                    "h": target_words[j1]["h"]
                }

            })

            continue

        # -----------------------------
        # MULTI-WORD REPLACEMENT
        # -----------------------------

        if len(old_words) > 1 or len(new_words) > 1:

            old_text = " ".join(old_words)
            new_text = " ".join(new_words)

            print(
                f"PHRASE CHANGE: {old_text} -> {new_text}"
            )

            source_boxes = source_words[i1:i2]
            target_boxes = target_words[j1:j2]

            if len(source_boxes) == 0 or len(target_boxes) == 0:
                continue

            sx1 = min(b["x"] for b in source_boxes)
            sy1 = min(b["y"] for b in source_boxes)

            sx2 = max(
                b["x"] + b["w"]
                for b in source_boxes
            )

            sy2 = max(
                b["y"] + b["h"]
                for b in source_boxes
            )

            tx1 = min(b["x"] for b in target_boxes)
            ty1 = min(b["y"] for b in target_boxes)

            tx2 = max(
                b["x"] + b["w"]
                for b in target_boxes
            )

            ty2 = max(
                b["y"] + b["h"]
                for b in target_boxes
            )

            filtered_changes.append({

                "old": old_text,
                "new": new_text,

                "source_box": {
                    "x": sx1,
                    "y": sy1,
                    "w": sx2 - sx1,
                    "h": sy2 - sy1
                },

                "target_box": {
                    "x": tx1,
                    "y": ty1,
                    "w": tx2 - tx1,
                    "h": ty2 - ty1
                }

            })

            continue

        # -----------------------------
        # SINGLE WORD REPLACEMENT
        # -----------------------------

        pair_count = min(
            len(old_words),
            len(new_words)
        )

        for idx in range(pair_count):

            old_word = old_words[idx]
            new_word = new_words[idx]

            if is_real_change(
                old_word,
                new_word
            ):

                filtered_changes.append({

                    "old": old_word,
                    "new": new_word,

                    "source_box": {
                        "x": source_words[i1 + idx]["x"],
                        "y": source_words[i1 + idx]["y"],
                        "w": source_words[i1 + idx]["w"],
                        "h": source_words[i1 + idx]["h"]
                    },

                    "target_box": {
                        "x": target_words[j1 + idx]["x"],
                        "y": target_words[j1 + idx]["y"],
                        "w": target_words[j1 + idx]["w"],
                        "h": target_words[j1 + idx]["h"]
                    }

                })

    print("\nFILTERED CHANGES:")
    print(filtered_changes)

    return filtered_changes