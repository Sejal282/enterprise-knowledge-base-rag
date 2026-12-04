import pymupdf

from app.pdf_utils import extract_text_from_pdf


def test_extract_text_from_pdf(tmp_path):
    pdf_path = tmp_path / "sample.pdf"

    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Employee Remote Work Policy")
    page.insert_text((72, 100), "Employees may work remotely with approval.")
    doc.save(pdf_path)
    doc.close()

    extracted_text = extract_text_from_pdf(pdf_path)

    assert "Employee Remote Work Policy" in extracted_text
    assert "Employees may work remotely with approval." in extracted_text


def test_extract_text_from_multiple_pdf_pages(tmp_path):
    pdf_path = tmp_path / "multi_page.pdf"

    doc = pymupdf.open()

    page1 = doc.new_page()
    page1.insert_text((72, 72), "Page One - Company Policy")

    page2 = doc.new_page()
    page2.insert_text((72, 72), "Page Two - Security Guidelines")

    doc.save(pdf_path)
    doc.close()

    extracted_text = extract_text_from_pdf(pdf_path)

    assert "Page One - Company Policy" in extracted_text
    assert "Page Two - Security Guidelines" in extracted_text
def test_extract_text_from_pdf_preserves_table_rows(tmp_path):
    pdf_path = tmp_path / "employee_table.pdf"

    doc = pymupdf.open()
    page = doc.new_page()

    x_positions = [50, 200, 350, 500]
    y_positions = [50, 90, 130]

    for y in y_positions:
        page.draw_line(
            (x_positions[0], y),
            (x_positions[-1], y),
            width=1,
        )

    for x in x_positions:
        page.draw_line(
            (x, y_positions[0]),
            (x, y_positions[-1]),
            width=1,
        )

    rows = [
        ["Employee", "Department", "Salary"],
        ["Alice", "Engineering", "50000"],
    ]

    for row_index, row in enumerate(rows):
        for col_index, value in enumerate(row):
            page.insert_text(
                (
                    x_positions[col_index] + 5,
                    y_positions[row_index] + 25,
                ),
                value,
            )

    doc.save(pdf_path)
    doc.close()

    extracted_text = extract_text_from_pdf(pdf_path)

    assert "Employee | Department | Salary" in extracted_text
    assert "Alice | Engineering | 50000" in extracted_text
