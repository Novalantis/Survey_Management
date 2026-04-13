import uuid
from datetime import datetime, timezone

import pytest

from app.models.response import Response, ResponseAnswer
from app.models.survey import Question, QuestionOption, Survey, SurveyAssignment
from app.services import translation_service
from app.utils.sarvam_client import sarvam_client


class HTTPXMock:
    def __init__(self) -> None:
        self._responses = []
        self.requests = []

    def add_response(self, *, url: str, method: str = "POST", status_code: int = 200, json: dict | None = None) -> None:
        self._responses.append(
            {
                "url": url,
                "method": method.upper(),
                "status_code": status_code,
                "json": json or {},
            }
        )

    async def post(self, url: str, *, headers=None, json=None):
        self.requests.append({"url": url, "headers": headers or {}, "json": json})
        if not self._responses:
            raise AssertionError(f"Unexpected request: {url}")

        expected = self._responses.pop(0)
        assert expected["url"] == url
        assert expected["method"] == "POST"

        import httpx

        request = httpx.Request("POST", url, headers=headers, json=json)
        return httpx.Response(expected["status_code"], json=expected["json"], request=request)

    def assert_all_responses_were_requested(self) -> None:
        assert not self._responses


@pytest.fixture
def httpx_mock(monkeypatch):
    mock = HTTPXMock()
    monkeypatch.setattr(sarvam_client.session, "post", mock.post)
    return mock


@pytest.fixture
def translation_enabled(monkeypatch):
    monkeypatch.setattr(sarvam_client, "api_key", "test-sarvam-key")
    monkeypatch.setattr(sarvam_client, "enabled", True)
    return sarvam_client


@pytest.fixture
def translation_disabled(monkeypatch):
    monkeypatch.setattr(sarvam_client, "api_key", "")
    monkeypatch.setattr(sarvam_client, "enabled", False)
    return sarvam_client


def _create_translatable_survey(db_session, admin_a_user, surveyor_user):
    survey = Survey(
        id=uuid.uuid4(),
        title="Health Survey",
        description="Please answer honestly",
        created_by=admin_a_user.id,
        status="active",
        version=1,
    )
    db_session.add(survey)
    db_session.flush()

    for index, (question_text, options) in enumerate(
        [
            ("What is your name?", []),
            ("How do you feel today?", ["Good", "Bad"]),
            ("Any comments?", []),
        ],
        start=1,
    ):
        question = Question(
            id=uuid.uuid4(),
            survey_id=survey.id,
            question_text=question_text,
            type="text_short" if not options else "mcq_single",
            required=True,
            order_index=index,
        )
        db_session.add(question)
        db_session.flush()
        for option_index, option_text in enumerate(options, start=1):
            db_session.add(
                QuestionOption(
                    id=uuid.uuid4(),
                    question_id=question.id,
                    option_text=option_text,
                    value=option_text.lower(),
                    order_index=option_index,
                )
            )

    db_session.add(
        SurveyAssignment(
            id=uuid.uuid4(),
            survey_id=survey.id,
            assigned_to=surveyor_user.id,
            assigned_by=admin_a_user.id,
            assignment_type="direct",
            status="active",
        )
    )
    db_session.commit()
    return survey


def _create_response_with_answers(db_session, survey, surveyor_user):
    question = db_session.query(Question).filter(Question.survey_id == survey.id).order_by(Question.order_index.asc()).first()
    response = Response(
        id=uuid.uuid4(),
        survey_id=survey.id,
        user_id=surveyor_user.id,
        status="submitted",
        sync_id=uuid.uuid4(),
        sync_status="synced",
        captured_at=datetime.now(timezone.utc),
        survey_version=1,
    )
    db_session.add(response)
    db_session.flush()
    db_session.add(
        ResponseAnswer(
            id=uuid.uuid4(),
            response_id=response.id,
            question_id=question.id,
            answer_text="I am feeling well",
        )
    )
    db_session.commit()
    return response


def test_get_supported_languages(client):
    response = client.get("/api/v1/translation/languages")
    assert response.status_code == 200
    data = response.json()["data"]["languages"]
    assert len(data) == 11
    assert any(item["code"] == "hi-IN" for item in data)


def test_translate_text_success(client, surveyor_token, translation_enabled, httpx_mock):
    httpx_mock.add_response(
        url="https://api.sarvam.ai/translate",
        json={"translated_text": "नमस्ते"},
    )
    response = client.post(
        "/api/v1/translation/translate",
        headers={"Authorization": surveyor_token},
        json={"text": "Hello", "target_language": "hi-IN", "source_language": "en-IN"},
    )
    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["translated_text"] == "नमस्ते"
    assert payload["cached"] is False
    httpx_mock.assert_all_responses_were_requested()


def test_translate_text_same_language(client, surveyor_token, translation_enabled, httpx_mock):
    response = client.post(
        "/api/v1/translation/translate",
        headers={"Authorization": surveyor_token},
        json={"text": "Hello", "target_language": "en-IN", "source_language": "en-IN"},
    )
    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["translated_text"] == "Hello"
    assert payload["cached"] is False
    assert httpx_mock.requests == []


def test_translate_text_sarvam_disabled(client, surveyor_token, translation_disabled):
    response = client.post(
        "/api/v1/translation/translate",
        headers={"Authorization": surveyor_token},
        json={"text": "Hello", "target_language": "hi-IN", "source_language": "en-IN"},
    )
    assert response.status_code == 200
    assert response.json()["data"]["translated_text"] == "Hello"


def test_translate_text_sarvam_error(client, surveyor_token, translation_enabled, httpx_mock):
    httpx_mock.add_response(
        url="https://api.sarvam.ai/translate",
        status_code=500,
        json={"message": "server error"},
    )
    response = client.post(
        "/api/v1/translation/translate",
        headers={"Authorization": surveyor_token},
        json={"text": "Hello", "target_language": "hi-IN", "source_language": "en-IN"},
    )
    assert response.status_code == 200
    assert response.json()["data"]["translated_text"] == "Hello"


def test_batch_translate_max_exceeded(client, surveyor_token):
    response = client.post(
        "/api/v1/translation/translate/batch",
        headers={"Authorization": surveyor_token},
        json={
            "texts": [f"text-{index}" for index in range(51)],
            "target_language": "hi-IN",
            "source_language": "en-IN",
        },
    )
    assert response.status_code == 422


def test_detect_language(client, surveyor_token, translation_enabled, httpx_mock):
    httpx_mock.add_response(
        url="https://api.sarvam.ai/text-analytics/detect-language",
        json={"language_code": "hi-IN", "confidence": 0.98},
    )
    response = client.post(
        "/api/v1/translation/detect",
        headers={"Authorization": surveyor_token},
        json={"text": "नमस्ते"},
    )
    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["detected_language"] == "hi-IN"
    assert payload["confidence"] == 0.98


def test_translate_survey_endpoint(
    client,
    db_session,
    admin_a_user,
    surveyor_user,
    surveyor_token,
    translation_enabled,
    httpx_mock,
):
    survey = _create_translatable_survey(db_session, admin_a_user, surveyor_user)
    for translated_text in [
        "स्वास्थ्य सर्वेक्षण",
        "कृपया ईमानदारी से उत्तर दें",
        "आपका नाम क्या है?",
        "आज आप कैसा महसूस कर रहे हैं?",
        "अच्छा",
        "बुरा",
        "कोई टिप्पणी?",
    ]:
        httpx_mock.add_response(
            url="https://api.sarvam.ai/translate",
            json={"translated_text": translated_text},
        )

    response = client.get(
        f"/api/v1/translation/surveys/{survey.id}/translate",
        headers={"Authorization": surveyor_token},
        params={"lang": "hi-IN"},
    )
    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["title"] == "स्वास्थ्य सर्वेक्षण"
    assert payload["description"] == "कृपया ईमानदारी से उत्तर दें"
    assert payload["questions"][0]["question_text"] == "आपका नाम क्या है?"
    assert payload["questions"][1]["options"][0]["option_text"] == "अच्छा"
    assert payload["questions"][2]["question_text"] == "कोई टिप्पणी?"


def test_translation_cached(fake_redis_client, translation_enabled, httpx_mock):
    httpx_mock.add_response(
        url="https://api.sarvam.ai/translate",
        json={"translated_text": "नमस्ते"},
    )

    import asyncio

    first = asyncio.run(
        translation_service.get_cached_translation("Hello", "hi-IN", "en-IN", fake_redis_client)
    )
    second = asyncio.run(
        translation_service.get_cached_translation("Hello", "hi-IN", "en-IN", fake_redis_client)
    )

    assert first == ("नमस्ते", False)
    assert second == ("नमस्ते", True)
    assert len(httpx_mock.requests) == 1


def test_translate_response_answers_endpoint(
    client,
    db_session,
    admin_a_user,
    surveyor_user,
    admin_token,
    translation_enabled,
    httpx_mock,
):
    survey = _create_translatable_survey(db_session, admin_a_user, surveyor_user)
    response_model = _create_response_with_answers(db_session, survey, surveyor_user)
    httpx_mock.add_response(
        url="https://api.sarvam.ai/translate",
        json={"translated_text": "मैं अच्छा महसूस कर रहा हूँ"},
    )

    response = client.post(
        f"/api/v1/translation/responses/{response_model.id}/translate-answers",
        headers={"Authorization": admin_token},
        params={"lang": "hi-IN"},
    )
    assert response.status_code == 200
    assert response.json()["data"]["answers"][0]["answer_text"] == "मैं अच्छा महसूस कर रहा हूँ"
