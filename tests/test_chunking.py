import pytest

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
