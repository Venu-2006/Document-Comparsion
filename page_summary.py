import difflib
import re

def build_word_level_changes(
    source_text,
    target_text
):
    source_words = source_text.split()
    target_words = target_text.split()

    matcher = difflib.SequenceMatcher(
        None,
        source_words,
        target_words
    )

    changes = []

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():

        if tag == "replace":

            old_text = " ".join(
                source_words[i1:i2]
            )

            new_text = " ".join(
                target_words[j1:j2]
            )

            if old_text and new_text:

                changes.append(
                    f"{old_text} → {new_text}"
                )

    return changes
def _clip_text(text: str, limit: int = 6000) -> str:
    text = text.strip()
    if len(text) <= limit:
        return text
    return text[:limit] + "\n...[truncated]..."
def is_noise(text):

    text = text.strip()

    if not text:
        return True

    # Too short
    if len(text) < 8:
        return True

    alpha_count = sum(
        c.isalpha()
        for c in text
    )

    # Not enough letters
    if alpha_count < 5:
        return True

    # Random OCR junk
    if alpha_count / len(text) < 0.5:
        return True

    return False

def _build_line_diff_notes(
    source_text: str,
    target_text: str,
    max_items: int = 12
) -> str:

    source_lines = [
        line.strip()
        for line in source_text.splitlines()
        if line.strip()
    ]

    target_lines = [
        line.strip()
        for line in target_text.splitlines()
        if line.strip()
    ]

    diff = list(
        difflib.ndiff(
            source_lines,
            target_lines
        )
    )
    

    removed = []
    added = []

    for item in diff:

        if item.startswith("- "):

            line = item[2:].strip()

            if (
                line
                and
                not is_noise(line)
                and
                line not in removed
            ):
                removed.append(line)

        elif item.startswith("+ "):

            line = item[2:].strip()

            if (
                line
                and
                not is_noise(line)
                and
                line not in added
            ):
                added.append(line)

        if (
            len(removed) >= max_items
            and
            len(added) >= max_items
        ):
            break

    parts = []

    if removed:

        parts.append(
            "Removed lines:\n"
            + "\n".join(
                f"- {x}"
                for x in removed[:max_items]
            )
        )

    if added:

        parts.append(
            "Added lines:\n"
            + "\n".join(
                f"- {x}"
                for x in added[:max_items]
            )
        )

    if not parts:

        return (
            "No meaningful OCR text changes detected."
        )

    return "\n\n".join(parts)

def generate_page_summary(
    page_number: int,
    source_image_path: str,
    target_image_path: str,
    source_text: str,
    target_text: str,
    visual_region_count: int,
    has_structured_changes: bool = False
) -> str:

    line_changes = _build_line_diff_notes(
    source_text,
    target_text
)
    word_changes = []
    summary_parts = [
        f"Page {page_number}"
    ]

    if word_changes:

        summary_parts.append(
            "\nText Changes:"
        )

        for change in word_changes[:10]:

            summary_parts.append(
                f"\n• {change}"
            )

    elif (
        not has_structured_changes
        and
        line_changes
        and
        "No meaningful OCR text changes detected."
        not in line_changes
    ):

        summary_parts.append(
            f"\nText Changes:\n{line_changes}"
        )

  

    if (
        "No meaningful OCR text changes detected."
        in line_changes
        and
        visual_region_count == 0
    ):

        summary_parts.append(
            "\nNo changes detected."
        )

    return "\n".join(summary_parts)