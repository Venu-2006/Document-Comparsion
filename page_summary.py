import difflib
import re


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
    
    summary_parts = [
        f"Page {page_number}"
    ]

    if (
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