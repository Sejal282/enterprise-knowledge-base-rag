from types import SimpleNamespace

from app import llm


def test_generate_answer_uses_question_and_context(monkeypatch):
    captured = {}

    def fake_generate_content(model, contents):
        captured["model"] = model
        captured["contents"] = contents

        return SimpleNamespace(
            text="Remote work requires manager approval."
        )

    monkeypatch.setattr(
        llm.client.models,
        "generate_content",
        fake_generate_content,
    )

    answer = llm.generate_answer(
        question="Who approves remote work?",
        context="Remote work requires approval from the employee's manager.",
    )

    assert answer == "Remote work requires manager approval."

    assert captured["model"] == llm.MODEL_NAME
    assert "Who approves remote work?" in captured["contents"]
    assert (
        "approval from the employee's manager"
        in captured["contents"]
    )
    assert (
        "Do not invent policies, procedures, names, dates, or facts."
        in captured["contents"]
    )
def test_generate_answer_rejects_empty_response(monkeypatch):
    def fake_generate_content(model, contents):
        return SimpleNamespace(text="")

    monkeypatch.setattr(
        llm.client.models,
        "generate_content",
        fake_generate_content,
    )

    import pytest

    with pytest.raises(
        RuntimeError,
        match="Gemini returned an empty answer",
    ):
        llm.generate_answer(
            question="Who approves remote work?",
            context="Remote work requires manager approval.",
        )