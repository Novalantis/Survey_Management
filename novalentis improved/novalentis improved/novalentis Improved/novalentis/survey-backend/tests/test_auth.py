"""Auth tests."""

def test_login_success(client, super_admin_user):
    response = client.post(
        "/api/v1/auth/login",
        json={"email_or_phone": "super@example.com", "password": "password"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "access_token" in data["data"]
    assert "refresh_token" in data["data"]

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
