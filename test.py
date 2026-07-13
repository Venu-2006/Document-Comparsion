# test_word_diff.py

from ocr_word_diff import find_word_changes

changes = find_word_changes(
    "screenshots/page_1_source_original.png",
    "screenshots/page_1_target_original.png"
)

for c in changes:
    print(c)
