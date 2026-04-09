"""Response tests."""
import uuid

def test_submit_response_not_assigned(client, surveyor_token, sample_survey):
    response = client.post(
        "/api/v1/responses",
        headers={"Authorization": surveyor_token},
        json={
            "survey_id": str(sample_survey.id),
            "sync_id": str(uuid.uuid4()),
            "captured_at": "2023-01-01T12:00:00Z",
            "answers": []
        }
    )
    # Should be 422 Business Rule Error because not assigned
    assert response.status_code == 422
