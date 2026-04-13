import pytest
import uuid
from app.models.user import User, Role
from app.models.survey import Survey, Question
from app.core.security import hash_password, create_access_token
from datetime import datetime

def test_centralized_authz_scoped_access(client, db_session, seed_roles):
    # Setup two regions
    from app.models.region import Region
    region_a = Region(id=uuid.uuid4(), name="Region A", code="RA")
    region_b = Region(id=uuid.uuid4(), name="Region B", code="RB")
    db_session.add_all([region_a, region_b])
    db_session.flush()

    # Admin B for Region A
    admin_b = User(
        id=uuid.uuid4(), name="Admin B", email="admin_b@regiona.com", phone="9000000001",
        password_hash=hash_password("password"), role_id=3, region_id=region_a.id, status="active"
    )
    db_session.add(admin_b)
    
    # Surveyor for Region B
    surveyor_b = User(
        id=uuid.uuid4(), name="Surveyor B", email="survey_b@regionb.com", phone="9000000002",
        password_hash=hash_password("password"), role_id=5, region_id=region_b.id, status="active"
    )
    db_session.add(surveyor_b)
    db_session.flush()


    token_b = f"Bearer {create_access_token({'sub': str(admin_b.id), 'role': 'admin_b'})}"

    payload = {
        "name": "New User",
        "email": "new@example.com",
        "phone": "9999999999",
        "password": "password",
        "role_id": 5,
        "region_id": str(region_b.id)
    }
    response = client.post("/api/v1/users", json=payload, headers={"Authorization": token_b})
    assert response.status_code == 403
    assert "permit" in response.json()["error"]["message"].lower()

def test_survey_question_validation_matrix(client, db_session, admin_token, sample_survey):
    # Setup a matrix question
    from app.models.survey import Question, QuestionOption
    q = Question(
        id=uuid.uuid4(), survey_id=sample_survey.id, type="matrix", 
        question_text="Rate our services", order_index=1, required=True
    )
    db_session.add(q)
    db_session.flush()

    # Valid Submission (Mock JSON)
    payload = {
        "survey_id": str(sample_survey.id),
        "sync_id": str(uuid.uuid4()),
        "captured_at": datetime.now().isoformat(),
        "answers": [
            {
                "question_id": str(q.id),
                "answer_json": {"Service Quality": "Excellent", "Support": "Good"}
            }
        ]
    }
    
    # Ensure survey is active for sync
    sample_survey.status = "active"
    db_session.flush()
    
    # Mock surveyor user
    surveyor = User(
        id=uuid.uuid4(), name="Surveyor Test", email="stest@ex.com", phone="1234567890",
        password_hash=hash_password("pw"), role_id=5, status="active"
    )
    db_session.add(surveyor)
    from app.models.survey import SurveyAssignment
    db_session.add(SurveyAssignment(
        survey_id=sample_survey.id, 
        assigned_to=surveyor.id,
        assigned_by=surveyor.id, # Mock same for test
        assignment_type="direct",
        status="assigned"
    ))
    db_session.flush()

    token = f"Bearer {create_access_token({'sub': str(surveyor.id), 'role': 'surveyor'})}"
    response = client.post("/api/v1/responses/sync", json={"responses": [payload]}, headers={"Authorization": token})
    assert response.status_code == 200
    assert response.json()["data"]["synced"] == 1

def test_immutability_of_approved_response(client, db_session, surveyor_token, surveyor_user, sample_survey):
    from app.models.response import Response
    sync_id = uuid.uuid4()
    # USE ACTUAL DATETIME OBJECTS for SQLite
    resp = Response(
        id=uuid.uuid4(), survey_id=sample_survey.id, user_id=surveyor_user.id,
        status="approved", sync_id=sync_id, captured_at=datetime.now()
    )
    db_session.add(resp)
    
    # NEW: Must also have an assignment to allow sync logic to reach the status check
    from app.models.survey import SurveyAssignment
    db_session.add(SurveyAssignment(
        survey_id=sample_survey.id, 
        assigned_to=surveyor_user.id,
        assigned_by=surveyor_user.id,
        assignment_type="direct",
        status="assigned"
    ))
    sample_survey.status = "active"
    db_session.flush()

    # Attempt to sync/update the same sync_id with newer data
    payload = {
        "responses": [{
            "survey_id": str(sample_survey.id),
            "sync_id": str(sync_id),
            "captured_at": datetime.now().isoformat(),
            "answers": []
        }]
    }
    response = client.post("/api/v1/responses/sync", json=payload, headers={"Authorization": surveyor_token})
    assert response.status_code == 200
    results = response.json()["data"]["results"]
    assert results[0]["status"] == "error"
    assert "approved" in results[0]["error"]

def test_custom_report_generation(client, super_admin_token):
    payload = {
        "filters": {
            "status": "approved"
        },
        "metrics": ["summary", "trends"],
        "format": "json"
    }
    response = client.post("/api/v1/analytics/custom-report", json=payload, headers={"Authorization": super_admin_token})
    assert response.status_code == 200
    data = response.json()["data"]
    assert "report_id" in data
    assert "summary" in data
    assert "insights" in data
