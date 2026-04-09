"""User route tests."""

def test_bootstrap_super_admin(client):
    response = client.post(
        "/api/v1/users/bootstrap-super-admin",
        json={
            "name": "Bootstrap Super Admin",
            "email": "bootstrap.super@example.com",
            "phone": "8888888888",
            "password": "Password123",
        }
    )
    assert response.status_code == 201
    assert response.json()["data"]["email"] == "bootstrap.super@example.com"

def test_list_users_as_admin(client, admin_token):
    response = client.get(
        "/api/v1/users",
        headers={"Authorization": admin_token},
    )
    assert response.status_code == 200
    assert "data" in response.json()

def test_list_users_as_surveyor_forbidden(client, surveyor_token):
    response = client.get(
        "/api/v1/users",
        headers={"Authorization": surveyor_token},
    )
    assert response.status_code == 403

def test_create_user(client, admin_token):
    response = client.post(
        "/api/v1/users",
        headers={"Authorization": admin_token},
        json={
            "name": "New User",
            "email": "newuser@example.com",
            "phone": "9999999999",
            "password": "Password123",
            "role_id": 5
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["data"]["email"] == "newuser@example.com"


def test_super_admin_can_create_admin_user(client, super_admin_token):
    response = client.post(
        "/api/v1/users/admins",
        headers={"Authorization": super_admin_token},
        json={
            "name": "Admin B User",
            "email": "adminb.user@example.com",
            "phone": "7777777777",
            "password": "Password123",
            "role_name": "admin_b"
        }
    )
    assert response.status_code == 201
    assert response.json()["data"]["email"] == "adminb.user@example.com"


def test_admin_a_cannot_create_admin_a_user(client, admin_token):
    response = client.post(
        "/api/v1/users/admins",
        headers={"Authorization": admin_token},
        json={
            "name": "Peer Admin",
            "email": "peer.admin@example.com",
            "phone": "6666666666",
            "password": "Password123",
            "role_name": "admin_a"
        }
    )
    assert response.status_code == 403


def test_super_admin_can_create_survey_supervisor(client, super_admin_token):
    response = client.post(
        "/api/v1/users/admins",
        headers={"Authorization": super_admin_token},
        json={
            "name": "Supervisor User",
            "email": "survey.supervisor@example.com",
            "phone": "6655443322",
            "password": "Password123",
            "role_name": "survey_supervisor"
        }
    )
    assert response.status_code == 201
    assert response.json()["data"]["role"]["role_name"] == "survey_supervisor"
