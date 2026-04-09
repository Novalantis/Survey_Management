"""Auth tests."""

def test_login_success(client, super_admin_user):
    response = client.post(
        "/api/v1/auth/login",
        json={"email_or_phone": "super@example.com", "password": "password", "client_type": "web"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "access_token" in data["data"]
    assert "refresh_token" in data["data"]
    assert data["data"]["role_name"] == "super_admin"
    assert data["data"]["app_access"] is False

def test_login_invalid_password(client, super_admin_user):
    response = client.post(
        "/api/v1/auth/login",
        json={"email_or_phone": "super@example.com", "password": "wrongpassword"},
    )
    assert response.status_code == 401
    assert response.json()["success"] is False

def test_get_me(client, super_admin_token):
    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": super_admin_token},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"]["email"] == "super@example.com"
    assert data["data"]["role"]["role_name"] == "super_admin"


def test_app_login_allowed_only_for_surveyor(client, super_admin_user, surveyor_user):
    blocked = client.post(
        "/api/v1/auth/login",
        json={"email_or_phone": "super@example.com", "password": "password", "client_type": "app"},
    )
    assert blocked.status_code == 401

    allowed = client.post(
        "/api/v1/auth/login",
        json={"email_or_phone": "surveyor@example.com", "password": "password", "client_type": "app"},
    )
    assert allowed.status_code == 200
    assert allowed.json()["data"]["app_access"] is True
