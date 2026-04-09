"""Approval workflow tests."""
import uuid

def test_super_admin_reject_without_remarks(client, super_admin_token):
    response = client.post(
        f"/api/v1/approvals/{uuid.uuid4()}/reject",
        headers={"Authorization": super_admin_token},
        json={"remarks": "short"}
    )
    assert response.status_code == 422

def test_reject_without_remarks(client, admin_token):
    # Fails immediately from schema validation before DB hit
    response = client.post(
        f"/api/v1/approvals/{uuid.uuid4()}/reject",
        headers={"Authorization": admin_token},
        json={"remarks": "short"}
    )
    assert response.status_code == 422
