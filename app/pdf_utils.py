import pymupdf
from pathlib import Path


def extract_text_from_pdf(file_path: str | Path) -> str:
    """
    Extract selectable text from a PDF, preserving detected table rows.
    """
    extracted_pages = []

    with pymupdf.open(file_path) as pdf:
        for page in pdf:
            tables = page.find_tables(use_layout=False).tables

            table_bboxes = [
                table.bbox
                for table in tables
            ]

            elements = []

            for block in page.get_text("blocks", sort=True):
                x0, y0, x1, y1, text = block[:5]

                if not text.strip():
                    continue

                center_x = (x0 + x1) / 2
                center_y = (y0 + y1) / 2

                inside_table = any(
                    tx0 <= center_x <= tx1
                    and ty0 <= center_y <= ty1
                    for tx0, ty0, tx1, ty1 in table_bboxes
                )

                if not inside_table:
                    elements.append((y0, x0, text.strip()))

            for table in tables:
                rows = table.extract()
                table_text = []

                for row in rows:
                    cells = [
                        str(cell).strip() if cell is not None else ""
                        for cell in row
                    ]

                    if any(cells):
                        table_text.append(" | ".join(cells))

                if table_text:
                    x0, y0, _, _ = table.bbox
                    elements.append((y0, x0, "\n".join(table_text)))

            elements.sort(key=lambda item: (item[0], item[1]))

            page_text = "\n".join(
                element[2] for element in elements
            ).strip()

            if page_text:
                extracted_pages.append(page_text)

    return "\n\n".join(extracted_pages)
