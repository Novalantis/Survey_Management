"""Question tests."""

def test_add_question_to_draft(client, admin_token, sample_survey):
    response = client.post(
        f"/api/v1/surveys/{sample_survey.id}/questions",
        headers={"Authorization": admin_token},
        json={
            "question_text": "How old are you?",
            "type": "text_short",
            "required": True,
            "order_index": 1,
            "options": []
        }
    )
    assert response.status_code == 201
    assert response.json()["data"]["question_text"] == "How old are you?"
