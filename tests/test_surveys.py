"""Survey tests."""

def test_create_survey(client, admin_token):
    response = client.post(
        "/api/v1/surveys",
        headers={"Authorization": admin_token},
        json={
            "title": "Initial Survey",
            "description": "Desc",
            "questions": []
        }
    )
    assert response.status_code == 201
    assert response.json()["data"]["title"] == "Initial Survey"

def test_surveyor_cannot_create(client, surveyor_token):
    response = client.post(
        "/api/v1/surveys",
        headers={"Authorization": surveyor_token},
        json={
            "title": "Hacked Survey",
        }
    )
    assert response.status_code == 403

def test_assign_survey(client, admin_token, sample_survey, surveyor_user):
    # Assign
    response = client.post(
        f"/api/v1/surveys/{sample_survey.id}/assign",
        headers={"Authorization": admin_token},
        json={
            "assignee_ids": [str(surveyor_user.id)],
            "assignment_type": "direct"
        }
    )
    assert response.status_code == 201
    assert response.json()["data"]["assigned"] == 1
