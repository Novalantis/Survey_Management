"""Batch sync tests."""
import uuid

def test_sync_batch_empty_or_unassigned(client, surveyor_token, sample_survey):
    # Test batch isolation logic - unassigned fails, but doesn't crash
    sync_id = str(uuid.uuid4())
    response = client.post(
        "/api/v1/responses/sync-batch",
        headers={"Authorization": surveyor_token},
        json={
            "responses": [
                {
                    "survey_id": str(sample_survey.id),
                    "sync_id": sync_id,
                    "captured_at": "2023-01-01T12:00:00Z",
                    "answers": []
                }
            ]
        }
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["total"] == 1
    assert data["errors"] == 1
    assert data["results"][0]["status"] == "error"
