import os
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("API_TOKEN", "test-token")
from google.genai import errors
from app.main import app
from app.services import gemini

TOKEN = {"X-API-Token": os.environ["API_TOKEN"]}
client = TestClient(app, headers={**TOKEN, "X-Gemini-API-Key": "caller-key"})


class FakeGemini:
    """Stands in for genai.Client so tests never touch the network or need a real key."""

    def __init__(self):
        self.keys = []
        self.error = None
        self.text = (
            '```json\n[{"type": "mcq", "prompt": "Q?", "options": ["a", "b", "c", "d"], '
            '"correctAnswer": "a", "explanation": "e", "difficulty": "easy"}]\n```'
        )
        self.models = self
        self.aio = self

    def __call__(self, *, api_key, vertexai):
        self.keys.append(api_key)
        return self

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return None

    async def generate_content(self, *, model, contents):
        if self.error:
            raise self.error
        return SimpleNamespace(text=self.text)


@pytest.fixture(autouse=True)
def fake_gemini(monkeypatch):
    fake = FakeGemini()
    monkeypatch.setattr(gemini.genai, "Client", fake)
    return fake

def test_health_check():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_generate_requires_token():
    response = TestClient(app).post("/generate", json={"text": "x"})
    assert response.status_code == 401

def test_generate_questions():
    payload = {
        "text": "Software testing is a process.",
        "question_type": "mcq",
        "count": 1
    }
    response = client.post("/generate", json=payload)
    assert response.status_code == 200
    assert "questions" in response.json()
    assert isinstance(response.json()["questions"], list)

def test_study_plan():
    payload = {
        "text": "Software testing syllabus.",
        "weeks": 2,
        "weak_topics": ["unit testing"]
    }
    response = client.post("/study-plan", json=payload)
    assert response.status_code == 200
    assert "plan" in response.json()
    assert isinstance(response.json()["plan"], str)

ROUTES = ["/generate", "/study-plan"]

@pytest.mark.parametrize("route", ROUTES)
@pytest.mark.parametrize("headers", [{}, {"X-Gemini-API-Key": "  "}])
def test_missing_gemini_key_is_refused(route, headers, fake_gemini, monkeypatch):
    # A key in the server environment must never be used for callers.
    monkeypatch.setenv("GEMINI_API_KEY", "server-key")
    response = TestClient(app).post(route, json={"text": "x"}, headers={**TOKEN, **headers})
    assert response.status_code == 400
    assert "X-Gemini-API-Key" in response.json()["detail"]
    assert fake_gemini.keys == []

@pytest.mark.parametrize("route", ROUTES)
def test_each_request_uses_its_own_key(route, fake_gemini):
    for key in ("key-a", "key-b"):
        assert client.post(route, json={"text": "x"}, headers={"X-Gemini-API-Key": key}).status_code == 200
    assert fake_gemini.keys == ["key-a", "key-b"]

@pytest.mark.parametrize("route", ROUTES)
@pytest.mark.parametrize("gemini_code, expected", [(400, 400), (403, 400), (429, 429), (503, 500)])
def test_gemini_errors(route, gemini_code, expected, fake_gemini):
    fake_gemini.error = errors.APIError(gemini_code, {"error": {"message": "m", "status": "S"}})
    assert client.post(route, json={"text": "x"}).status_code == expected
