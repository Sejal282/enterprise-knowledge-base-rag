
from unittest.mock import MagicMock

from app import tasks


def test_process_document_returns_not_found(monkeypatch):
    fake_db = MagicMock()

    fake_query = fake_db.query.return_value
    fake_query.filter.return_value.with_for_update.return_value.first.return_value = None

    monkeypatch.setattr(
        tasks,
        "SessionLocal",
        lambda: fake_db,
    )

    result = tasks.process_document.run(999999)

    assert result == {
        "status": "not_found",
        "document_id": 999999,
    }

    fake_db.close.assert_called_once()

def test_process_document_sets_needs_ocr_when_no_chunks(monkeypatch, tmp_path):
    fake_db = MagicMock()

    fake_document = MagicMock()
    fake_document.id = 10
    fake_document.filename = "scanned_test.pdf"

    fake_query = fake_db.query.return_value
    fake_query.filter.return_value.with_for_update.return_value.first.return_value = fake_document

    monkeypatch.setattr(
        tasks,
        "SessionLocal",
        lambda: fake_db,
    )

    # Create a temporary PDF file for the test.
    monkeypatch.setattr(tasks, "UPLOAD_DIR", tmp_path)
    (tmp_path / "scanned_test.pdf").touch()

    monkeypatch.setattr(
        tasks,
        "extract_text_from_pdf",
        lambda file_path: "",
    )

    monkeypatch.setattr(
        tasks,
        "split_text_into_chunks",
        lambda text: [],
    )

    result = tasks.process_document.run(10)

    assert result["status"] == "needs_ocr"
    assert result["document_id"] == 10
    assert result["chunks_created"] == 0

    assert fake_document.status == "needs_ocr"
    fake_db.commit.assert_called_once()
    fake_db.close.assert_called_once()
def test_process_document_completes_successfully(monkeypatch, tmp_path):
    fake_db = MagicMock()

    fake_document = MagicMock()
    fake_document.id = 20
    fake_document.filename = "sample.pdf"

    document_query = MagicMock()
    document_query.filter.return_value.with_for_update.return_value.first.return_value = fake_document

    chunk_query = MagicMock()

    fake_db.query.side_effect = [
        document_query,
        chunk_query,
    ]

    monkeypatch.setattr(
        tasks,
        "SessionLocal",
        lambda: fake_db,
    )

    monkeypatch.setattr(tasks, "UPLOAD_DIR", tmp_path)
    (tmp_path / "sample.pdf").touch()

    monkeypatch.setattr(
        tasks,
        "extract_text_from_pdf",
        lambda file_path: "This is sample extracted text.",
    )

    monkeypatch.setattr(
        tasks,
        "split_text_into_chunks",
        lambda text: ["chunk one", "chunk two"],
    )

    fake_embeddings = [
        MagicMock(tolist=lambda: [0.1, 0.2]),
        MagicMock(tolist=lambda: [0.3, 0.4]),
    ]

    monkeypatch.setattr(
        tasks.embedding_model,
        "encode",
        lambda chunks: fake_embeddings,
    )

    monkeypatch.setattr(
        tasks.redis_client,
        "scan_iter",
        lambda **kwargs: iter([]),
    )

    result = tasks.process_document.run(20)

    assert result == {
        "status": "completed",
        "document_id": 20,
        "chunks_created": 2,
    }

    assert fake_document.status == "completed"
    assert fake_db.add.call_count == 2
    fake_db.commit.assert_called_once()
    fake_db.close.assert_called_once()