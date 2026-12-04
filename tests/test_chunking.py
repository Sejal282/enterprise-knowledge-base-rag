import pytest

from app.chunking import split_text_into_chunks


def test_equipment_heading_starts_a_new_chunk():
    long_section = "General policy information. " * 30

    text = (
        "Introduction\n"
        + long_section
        + "\nEquipment and Workspace\n"
        + "Company equipment must be kept secure."
    )

    chunks = split_text_into_chunks(
        text,
        chunk_size=200,
        overlap=30,
    )

    assert any(
        chunk.startswith("Equipment and Workspace")
        for chunk in chunks
    )


def test_empty_text_returns_empty_list():
    assert split_text_into_chunks("") == []


def test_invalid_chunk_size_raises_error():
    with pytest.raises(ValueError):
        split_text_into_chunks("Sample text", chunk_size=0)


@pytest.mark.parametrize(
    "heading",
    [
        "1. Eligibility and Approval",
        "WORKING HOURS",
        "Equipment & Workspace",
        "Section 3: Information Security",
    ],
)
def test_common_heading_formats_start_new_chunks(heading):
    long_section = "General policy information. " * 30

    text = (
        "Introduction\n"
        + long_section
        + "\n"
        + heading
        + "\n"
        + "Employees must follow this policy."
    )

    chunks = split_text_into_chunks(
        text,
        chunk_size=200,
        overlap=30,
    )

    assert any(chunk.startswith(heading) for chunk in chunks)


def test_title_case_sentence_is_not_detected_as_heading():
    long_section = "General policy information. " * 30
    sentence = "Employees Must Follow Their Manager's Instructions"

    text = (
        "Introduction\n"
        + long_section
        + "\n"
        + sentence
        + "\n"
        + "This requirement applies to all employees."
    )

    chunks = split_text_into_chunks(
        text,
        chunk_size=200,
        overlap=30,
    )

    assert not any(chunk.startswith(sentence) for chunk in chunks)


def test_long_section_heading_is_preserved_in_every_chunk():
    heading = "Information Security"
    body = "Employees must protect company information. " * 40
    text = heading + "\n" + body

    chunks = split_text_into_chunks(
        text,
        chunk_size=200,
        overlap=30,
    )

    assert len(chunks) > 1
    assert all(chunk.startswith(heading) for chunk in chunks)
    assert all(len(chunk) <= 200 for chunk in chunks)


def test_bullet_list_content_is_preserved():
    text = """Employee Responsibilities
- employees must protect company information
- employees must use approved devices
- employees must report security incidents
"""

    chunks = split_text_into_chunks(text)

    assert len(chunks) == 1
    assert "- employees must protect company information" in chunks[0]
    assert "- employees must use approved devices" in chunks[0]
    assert "- employees must report security incidents" in chunks[0]


def test_long_bullet_list_items_are_preserved_across_chunks():
    bullets = [
        f"- Employee responsibility item number {i}."
        for i in range(1, 21)
    ]
    text = "Employee Responsibilities\n" + "\n".join(bullets)

    chunks = split_text_into_chunks(
        text,
        chunk_size=200,
        overlap=30,
    )

    combined_text = "\n".join(chunks)

    assert len(chunks) > 1
    assert all(
        bullet in combined_text
        for bullet in bullets
    )
    assert all(len(chunk) <= 200 for chunk in chunks)


def test_long_numbered_list_items_are_preserved_across_chunks():
    items = [
        f"{i}. Employee approval process instruction number {i}."
        for i in range(1, 21)
    ]
    text = "Document Approval Process\n" + "\n".join(items)

    chunks = split_text_into_chunks(
        text,
        chunk_size=200,
        overlap=30,
    )

    combined_text = "\n".join(chunks)

    assert len(chunks) > 1
    assert all(item in combined_text for item in items)
    assert all(chunk.startswith("Document Approval Process") for chunk in chunks)
    assert all(len(chunk) <= 200 for chunk in chunks)


def test_nested_list_items_preserve_indentation():
    items = [
        f"  a. Submit identity proof document number {i}."
        for i in range(1, 11)
    ]

    text = (
        "Employee Onboarding\n"
        "1. Complete documentation\n"
        + "\n".join(items)
        + "\n2. Complete orientation\n"
        + "  - Attend security training\n"
    )

    chunks = split_text_into_chunks(
        text,
        chunk_size=150,
        overlap=20,
    )

    combined_text = "\n".join(chunks)

    assert len(chunks) > 1
    assert all(item in combined_text for item in items)
    assert "  - Attend security training" in combined_text
    assert all(chunk.startswith("Employee Onboarding") for chunk in chunks)
    assert all(len(chunk) <= 150 for chunk in chunks)
