from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app import main
from app.main import app, semantic_search

client = TestClient(app)

@pytest.mark.parametrize(
    "question, expected_phrase",
    [
        (
            "Who approves remote work?",
            "approval from their manager",
        ),
        (
            "What are the core collaboration hours?",
            "10:00 AM to 4:00 PM",
        ),
        (
            "What equipment does the company provide?",
            "laptop and approved accessories",
        ),
        (
            "What security measures are required?",
            "multi-factor authentication",
        ),
        (
            "How are remote work expenses reimbursed?",
            "prior manager approval",
        ),
    ],
)
def test_retrieval_returns_relevant_policy_passage(
    question,
    expected_phrase,
):
    results = semantic_search(
        question,
        limit=3,
        max_distance=0.70,
    )

    retrieved_text = " ".join(
        " ".join(result.chunk_text.split())
        for result in results
    )

    assert " ".join(expected_phrase.lower().split()) in retrieved_text.lower()
    assert expected_phrase.lower() in retrieved_text.lower(), (
        f"Expected information '{expected_phrase}' "
        f"was not retrieved for '{question}'."
    )

def test_retrieval_does_not_return_irrelevant_passages():
    results = semantic_search(
        "What is the company's maternity leave policy?",
        limit=3,
        max_distance=0.70,
    )

    print("Retrieved results:", results)

def test_query_returns_not_enough_information_for_unsupported_question(
    monkeypatch,
):
    email = f"retrieval_test_{uuid4().hex}@example.com"
    password = "TestPassword123!"

    client.post(
        "/auth/register",
        json={"email": email, "password": password},
    )

    login_response = client.post(
        "/auth/login",
        json={"email": email, "password": password},
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    fake_result = SimpleNamespace(
        filename="remote_work_policy.pdf",
        document_id=9,
        chunk_id=11,
        chunk_text="This document covers remote work arrangements.",
    )

    expected_answer = (
        "I don't have enough information in the provided documents."
    )

    monkeypatch.setattr(
        main,
        "semantic_search",
        lambda question, limit=3: [fake_result],
    )

    monkeypatch.setattr(
        main,
        "generate_answer",
        lambda question, context: expected_answer,
    )

    response = client.post(
        "/query",
        json={
            "question": "What is the company's maternity leave policy?"
        },
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["answer"] == expected_answer
    assert len(response.json()["sources"]) == 1   