from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

user_email = "user@gmail.com"
user_password = "user"
admin_email = "admin@gmail.com"
admin_password = "admin"

user_token = None
admin_token = None


def setup_module():
    global user_token, admin_token
    client.post(
        "/users",
        json={
            "name": "Test User",
            "email": user_email,
            "password": user_password,
            "role": "USER",
        },
    )
    client.post(
        "/users",
        json={
            "name": "Admin User",
            "email": admin_email,
            "password": admin_password,
            "role": "ADMIN",
        },
    )
    user_token = client.post(
        "/login", json={"email": user_email, "password": user_password}
    ).json()["token"]
    admin_token = client.post(
        "/login", json={"email": admin_email, "password": admin_password}
    ).json()["token"]


def auth(token):
    return {"Authorization": f"Bearer {token}"}


# --- Auth tests ---


def test_duplicate_signup():
    resp = client.post(
        "/users",
        json={
            "name": "Dup",
            "email": user_email,
            "password": user_password,
            "role": "USER",
        },
    )
    assert resp.status_code == 409


def test_login():
    resp = client.post(
        "/login", json={"email": user_email, "password": user_password}
    )
    assert resp.status_code == 200
    assert resp.json()["role"] == "USER"


def test_invalid_login():
    resp = client.post(
        "/login", json={"email": "x@y.com", "password": "wrong"}
    )
    assert resp.status_code == 401


# --- RBAC tests ---


def test_unauthorized_create_form():
    resp = client.post(
        "/forms",
        json={"title": "Hack", "description": "", "fields": [{"name": "x", "type": "text", "required": False}]},
    )
    assert resp.status_code == 401


def test_user_cannot_create_form():
    resp = client.post(
        "/forms",
        json={"title": "Hack", "description": "", "fields": [{"name": "x", "type": "text", "required": False}]},
        headers=auth(user_token),
    )
    assert resp.status_code == 403


def test_admin_create_form():
    resp = client.post(
        "/forms",
        json={
            "title": "Feedback Form",
            "description": "Test Form",
            "fields": [
                {"name": "rating", "type": "number", "required": True},
                {"name": "comment", "type": "text", "required": False},
                {"name": "email", "type": "email", "required": True},
            ],
        },
        headers=auth(admin_token),
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["title"] == "Feedback Form"
    assert len(data["fields"]) == 3


def test_create_form_empty_fields():
    resp = client.post(
        "/forms",
        json={"title": "Bad", "description": "", "fields": []},
        headers=auth(admin_token),
    )
    assert resp.status_code == 400


# --- Open endpoints (no auth needed) ---


def test_get_forms():
    resp = client.get("/forms")
    assert resp.status_code == 200
    assert len(resp.json()) > 0


def test_get_single_form():
    resp = client.get("/forms/1")
    assert resp.status_code == 200
    assert resp.json()["id"] == 1


def test_get_form_not_found():
    resp = client.get("/forms/9999")
    assert resp.status_code == 404


# --- Admin-only operations ---


def test_user_cannot_update_form():
    resp = client.put(
        "/forms/1",
        json={"title": "Hacked"},
        headers=auth(user_token),
    )
    assert resp.status_code == 403


def test_admin_update_form():
    resp = client.put(
        "/forms/1",
        json={"title": "Updated Form", "description": "Updated desc"},
        headers=auth(admin_token),
    )
    assert resp.status_code == 200
    assert resp.json()["title"] == "Updated Form"


def test_admin_update_form_fields():
    resp = client.put(
        "/forms/1",
        json={
            "fields": [{"name": "score", "type": "number", "required": True}]
        },
        headers=auth(admin_token),
    )
    assert resp.status_code == 200
    assert len(resp.json()["fields"]) == 1
    assert resp.json()["fields"][0]["name"] == "score"


def test_user_cannot_delete_form():
    resp = client.delete("/forms/1", headers=auth(user_token))
    assert resp.status_code == 403


# --- Submission ---


def test_submit_unauthorized():
    resp = client.post("/forms/1/submit", json={"score": 10})
    assert resp.status_code == 401


def test_user_submit_form():
    resp = client.post(
        "/forms/1/submit",
        json={"score": 10},
        headers=auth(user_token),
    )
    assert resp.status_code == 200


def test_submit_missing_required():
    resp = client.post(
        "/forms/1/submit",
        json={},
        headers=auth(user_token),
    )
    assert resp.status_code == 400


def test_submit_wrong_type():
    resp = client.post(
        "/forms/1/submit",
        json={"score": "bad"},
        headers=auth(user_token),
    )
    assert resp.status_code == 400


# --- Responses (admin-only) ---


def test_user_cannot_get_responses():
    resp = client.get(
        "/forms/1/responses", headers=auth(user_token)
    )
    assert resp.status_code == 403


def test_admin_get_responses():
    resp = client.get(
        "/forms/1/responses", headers=auth(admin_token)
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["user_email"] == user_email


# --- Delete ---


def test_admin_delete_form():
    resp = client.delete("/forms/1", headers=auth(admin_token))
    assert resp.status_code == 200
    assert resp.json()["message"] == "deleted"


def test_form_deleted():
    resp = client.get("/forms/1")
    assert resp.status_code == 404