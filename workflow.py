from compare_engine import *
from page_text_extractor import extract_page_text
from page_summary import generate_page_summary
from gemini_region_analyzer import analyze_region
from document_summary import generate_document_summary
from visual_classifier import classify_visual_change
import os
from table_detector import analyze_table_change
from PIL import Image
from formatting_analyzer import analyze_formatting
from logo_detector import analyze_logo_change
from ocr_word_diff import find_word_changes
def run_comparison():

    results = []
    page_summaries = {}
    page_region_counts = {}

    change_stats = {
    "text": 0,
    "visual": 0,
    "layout": 0,
    "formatting": 0,
    "table": 0,
    "logo": 0
}
    source_pages = sorted(
        os.listdir("source_pages")
    )

    target_pages = sorted(
        os.listdir("target_pages")
    )

    scores = []

    total_pages = min(
        len(source_pages),
        len(target_pages)
    )

    # ==========================
    # Compare Pages
    # ==========================

    for page_num in range(total_pages):

        source_img = os.path.join(
            "source_pages",
            source_pages[page_num]
        )

        target_img = os.path.join(
            "target_pages",
            target_pages[page_num]
        )

        (
            contours,
            img1,
            img2,
            diff,
            score
        ) = compare_pages(
            source_img,
            target_img
        )

        scores.append(score)

        region_count = save_changes(
            contours,
            img1,
            img2,
            diff,
            page_num + 1
        )

        page_region_counts[
            page_num + 1
        ] = region_count

    # ==========================
    # Generate AI Summaries
    # ==========================

    for page_num in range(total_pages):

        page_no = page_num + 1

        source_original = (
            f"screenshots/page_{page_no}_source_original.png"
        )

        target_original = (
            f"screenshots/page_{page_no}_target_original.png"
        )
        page_ocr_changes = find_word_changes(
            source_original,
            target_original
        )

        print(
            "PAGE OCR CHANGES:",
            page_ocr_changes
        )
        source_marked = (
            f"screenshots/page_{page_no}_source_marked.png"
        )

        target_marked = (
            f"screenshots/page_{page_no}_target_marked.png"
        )

        if not (
            os.path.exists(source_original)
            and
            os.path.exists(target_original)
        ):
            continue

        try:

            source_text = extract_page_text(
                source_original
            )

            target_text = extract_page_text(
                target_original
            )

            summary = generate_page_summary(
                page_number=page_no,
                source_image_path=source_original,
                target_image_path=target_original,
                source_text=source_text,
                target_text=target_text,
                visual_region_count=page_region_counts.get(
                    page_no,
                    0
                ),
                has_structured_changes=True
            )

            # ==========================
            # Visual Region Analysis
            # ==========================

            region_count = page_region_counts.get(
                page_no,
                0
            )

            text_regions = 0
            layout_regions = 0
            visual_regions = 0
            formatting_regions = 0
            table_regions = 0
            logo_regions = 0
            formatting_types = []
            
            region_summary = ""
            
            
            for region in range(
                1,
                region_count + 1
            ):

                source_crop = (
                    f"screenshots/page_{page_no}_change_{region}_source.png"
                )

                target_crop = (
                    f"screenshots/page_{page_no}_change_{region}_target.png"
                )
                

                if (
                    not os.path.exists(source_crop)
                    or
                    not os.path.exists(target_crop)
                ):
                    continue
                
                
                
                try:

                    source_crop_text = extract_page_text(
                        source_crop
                    )

                    target_crop_text = extract_page_text(
                        target_crop
                    )

                    source_len = len(
                        source_crop_text.strip()
                    )

                    target_len = len(
                        target_crop_text.strip()
                    )

                    crop_width, crop_height = Image.open(
                        source_crop
                    ).size
                    
                    crop_area = crop_width * crop_height

                    text_length = max(
                        source_len,
                        target_len
                    )
                    print(
                        f"REGION={region}",
                        f"TEXT={text_length}",
                        f"AREA={crop_area}"
                    )
                    aspect_ratio = (
                        crop_width / crop_height
                        if crop_height > 0
                        else 1
                    )
                    

                    is_logo_candidate = (
                            crop_area < 100000
                            and
                            text_length < 10
                            and
                            aspect_ratio < 3
                        )
                    print(
                            f"AREA={crop_area} "
                            f"TEXT={text_length} "
                            f"RATIO={aspect_ratio}"
                        )
                    logo_result = {
                        "logo_change": False,
                        "type": ""
                    }
                    is_table_region = False
                    y_file = (
                        f"screenshots/page_{page_no}_change_{region}_y.txt"
                    )

                    with open(y_file) as f:

                        y = int(f.read())

                    page_height = Image.open(
                        source_original
                    ).size[1]

                    is_header_footer = (
                        y < page_height * 0.2
                        or
                        y > page_height * 0.8
                    )

                    print(
                        f"Y={y}, "
                        f"PAGE_HEIGHT={page_height}, "
                        f"HEADER_FOOTER={is_header_footer}"
                    )
                    if is_logo_candidate:
                        print("RUNNING LOGO DETECTOR")
                        logo_result = analyze_logo_change(
                            source_crop,
                            target_crop
                            
                        )
                    print(
                            f"REGION={region} | "
                            f"AREA={crop_area}, "
                            f"TEXT={text_length}, "
                            f"RATIO={aspect_ratio:.2f}, "
                            f"LOGO_CANDIDATE={is_logo_candidate}"
                        )
                    
                    formatting_result = analyze_formatting(
                        source_crop,
                        target_crop
                    )
                    table_result = analyze_table_change(
                        source_crop,
                        target_crop
                    )
                    print("TABLE =", table_result)        # TABLE
                    
                    print(
                        f"LOGO={logo_result['logo_change']} "
                        f"HEADER={is_header_footer}"
                    )
                    if (
                        logo_result["logo_change"]
                        and
                        is_header_footer
                        and
                        logo_regions == 0
                    ):

                        
                     if logo_regions == 0:
                        logo_regions += 1

                        change_stats["logo"] += 1

                        region_summary += (
                            f"\n\n• {logo_result['type']}"
                        )

                        continue
                    
                    if (
                        table_result["table_change"]
                        and
                        table_regions == 0
                        and
                        crop_area < 500000
                    ):

                        table_regions += 1

                        change_stats["table"] += 1

                        is_table_region = True

                        region_summary += (
                            f"\n\n• {table_result['type']}"
                        )
                        
                        is_table_region = True
                        # FORMATTING

                    if (
                            
                            formatting_result["formatting_change"]
                        ):

                            formatting_regions += 1

                            change_stats[
                                "formatting"
                            ] += 1

                            formatting_types.append(
                                formatting_result["type"]
                            )

                            region_summary += (
                                f"\n\n• "
                                f"{formatting_result['type']}"
                            )

                            
                    
                    if not is_table_region:

                        if crop_area < 15000:

                            visual_result = {
                                "type": "No Visual Change",
                                "confidence": 0
                            }

                        else:

                            visual_result = classify_visual_change(
                                source_crop,
                                target_crop
                            )
                           
                        if (
                            visual_result["confidence"] >= 80
                            and
                            visual_result["type"] != "No Visual Change"
                        ):

                            visual_regions += 1

                            change_stats["visual"] += 1

                            region_summary += (
                                f"\n\n• {visual_result['type']}"
                            )
                        print(
                            "VISUAL =",
                            visual_result
                        )

                        
                    
                    ocr_changes = page_ocr_changes

                    if len(ocr_changes) > 0:

                        source_marked_path = (
                            f"screenshots/page_{page_no}_source_marked.png"
                        )

                        target_marked_path = (
                            f"screenshots/page_{page_no}_target_marked.png"
                        )

                        source_marked_img = cv2.imread(
                            source_marked_path
                        )

                        target_marked_img = cv2.imread(
                            target_marked_path
                        )

                        xy_file = (
                            f"screenshots/page_{page_no}_change_{region}_xy.txt"
                        )

                        with open(xy_file) as f:

                            crop_x, crop_y = map(
                                int,
                                f.read().split(",")
                            )

                        
                        
                        print("OCR BOXES:")
                        print(page_ocr_changes)
                           
                        print("DRAWING OCR CHANGES:")
                        print(page_ocr_changes)
                        draw_word_boxes(
                            source_marked_img,
                            page_ocr_changes,
                            "source_box"
                            
                        )

                        draw_word_boxes(
                            target_marked_img,
                            page_ocr_changes,
                            "target_box"
                            
                        )
                        print("PAGE OCR CHANGES:", page_ocr_changes)
                        cv2.imwrite(
                            source_marked_path,
                            source_marked_img
                        )

                        cv2.imwrite(
                            target_marked_path,
                            target_marked_img
                        )

                    
                    
                    
                        
                        
                except Exception as e:

                    print(
                        f"Region {region} Error: {e}"
                    )
            if len(page_ocr_changes) > 0:

                        change_stats["text"] = len(page_ocr_changes)

                        for change in page_ocr_changes:

                            summary += (
                                f"\n• {change['old']} → {change['new']}"
                            )
            # --------------------------
            # Region Summary
            # --------------------------

            
            # Do not display text region counts
            pass
            final_summary = ""

            if logo_regions > 0:
                final_summary += (
                    "\n\nLogo Changes:\n"
                )

            if "Logo Replaced" in region_summary:
                final_summary += (
                    "\n• Logo Replaced\n"
                )
            

            if "Chart Modified" in region_summary:

                final_summary += (
                    "\n• Chart Modified\n"
                )

            if table_regions > 0:
                final_summary += (
                    "\n\nTable Changes:\n"
                )

            if "Table Modified" in region_summary:
                final_summary += (
                    "\n• Table Modified\n"
                )

            if formatting_regions > 0:

                final_summary += (
                    "\n\nFormatting Changes:\n"
                )

                for fmt in set(formatting_types):

                    final_summary += (
                        f"\n• {fmt}"
                    )
            if visual_regions > 0:

                final_summary += (
                    "\n\nVisual Changes:\n"
                    "\n• Image Modified\n"
                )
                    

            
                        

            region_summary = final_summary
            if (
                    layout_regions == 0
                    and
                    visual_regions == 0
                    and
                    formatting_regions == 0
                    and
                    table_regions == 0
                    and
                    logo_regions == 0

                ):

                region_summary += (
                    "\n\nNo visual changes detected."
                )

            # NEW
            if text_regions == 0:

                summary = f"Page {page_no}"

            if (
                    logo_regions > 0
                    or table_regions > 0
                    or visual_regions > 0
                    or formatting_regions > 0
                ):

                    full_summary = (
                        f"Page {page_no}"
                        + region_summary
                    )

            else:

                    full_summary = (
                        summary
                        + region_summary
                    )

            page_summaries[
                    page_no
                ] = full_summary
        except Exception as e:

            full_summary = (
                f"Summary Error: {str(e)}"
            )

            page_summaries[
                page_no
            ] = full_summary
        
        results.append({

        "page": page_no,

        "regions": page_region_counts.get(
            page_no,
            0
        ),

        "source": source_marked,

        "target": target_marked,

        "summary": page_summaries[
            page_no
        ]

    })

    avg_score = (
        sum(scores) / len(scores)
        if scores
        else 0
    )

    document_summary = (
        generate_document_summary(
            page_summaries
        )
    )

    return (
        results,
        avg_score,
        page_summaries,
        document_summary,
        change_stats
    )