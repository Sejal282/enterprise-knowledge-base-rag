from types import SimpleNamespace

import app.main as main


class FakeEmbedding:
    def tolist(self):
        return [0.1] * main.EMBEDDING_DIMENSIONS


class FakeResult:
    def __init__(self, rows):
        self.rows = rows

    def fetchall(self):
        return self.rows


class FakeConnection:
    def __init__(self, rows, captured):
        self.rows = rows
        self.captured = captured

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        pass

    def execute(self, query, parameters):
        self.captured["query"] = str(query)
        self.captured["parameters"] = parameters
        return FakeResult(self.rows)


def test_semantic_search_generates_embedding_and_executes_query(monkeypatch):
    captured = {}

    expected_rows = [
        SimpleNamespace(
            chunk_id=3,
            document_id=2,
            filename="remote_work_policy.pdf",
            chunk_text="Employees may work remotely with approval.",
            distance=0.24,
        )
    ]

    def fake_encode(question):
        captured["question"] = question
        return FakeEmbedding()

    fake_connection = FakeConnection(expected_rows, captured)

    monkeypatch.setattr(
        main.embedding_model,
        "encode",
        fake_encode,
    )

    monkeypatch.setattr(
        main.engine,
        "connect",
        lambda: fake_connection,
    )

    results = main.semantic_search(
        "What is the remote work policy?",
        limit=2,
        max_distance=0.55,
    )

    assert results == expected_rows

    assert captured["question"] == "What is the remote work policy?"

    assert captured["parameters"]["question_embedding"] == (
        [0.1] * main.EMBEDDING_DIMENSIONS
    )

    assert captured["parameters"]["max_distance"] == 0.55
    assert captured["parameters"]["result_limit"] == 2

    assert "row_number() over" in captured["query"].lower()
    assert "dc.embedding <=> :question_embedding" in captured["query"]
