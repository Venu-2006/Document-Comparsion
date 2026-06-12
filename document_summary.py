def generate_document_summary(
    page_summaries
):

    total_pages = len(page_summaries)

    modified_pages = 0

    for summary in page_summaries.values():

        if (
            "No changes detected."
            not in summary
        ):
            modified_pages += 1

    return f"""
Document Summary

Pages Compared: {total_pages}

Pages Modified: {modified_pages}
"""