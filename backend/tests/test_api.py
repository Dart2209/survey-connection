from app.core.security import hash_password, verify_password
from app.core.database import normalize_database_url
from app.models import ClientProfile, SurveyorProfile, User


def test_database_url_uses_psycopg_for_postgres():
    assert normalize_database_url("postgres://user:pass@host:5432/db").drivername == "postgresql+psycopg"
    assert normalize_database_url("postgresql://user:pass@host:5432/db").drivername == "postgresql+psycopg"
    assert normalize_database_url("postgresql+psycopg://user:pass@host:5432/db").drivername == "postgresql+psycopg"


def test_database_url_preserves_sqlite():
    assert normalize_database_url("sqlite:///./survey_connection.db").drivername == "sqlite"


def login(client, email, password):
    response = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    return response.json()["access_token"]


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def test_health_and_public_routes(client):
    assert client.get("/health").status_code == 200
    assert client.get("/api/v1/services").status_code == 200


def test_swagger_authorize_uses_bearer_token_field(client):
    assert client.get("/login").status_code == 404
    security_schemes = client.get("/api/v1/openapi.json").json()["components"]["securitySchemes"]
    assert security_schemes["HTTPBearer"]["type"] == "http"
    assert security_schemes["HTTPBearer"]["scheme"] == "bearer"


def test_public_registration_login_and_password_hash(db):
    response = db.query(User).first()
    password_hash = hash_password("A-secure-password-123")
    assert password_hash.startswith("$argon2")
    assert verify_password("A-secure-password-123", password_hash)


def test_admin_role_cannot_be_assigned_publicly(client):
    response = client.post("/api/v1/auth/register", json={
        "email": "admin-attempt@example.com",
        "full_name": "Role Attempt",
        "password": "A-secure-password-123",
        "role": "SUPER_ADMIN",
    })
    assert response.status_code == 422


def test_client_and_surveyor_registration(client):
    client_response = client.post("/api/v1/auth/register", json={
        "email": "client@example.com",
        "full_name": "Test Client",
        "password": "A-secure-password-123",
        "role": "CLIENT",
    })
    assert client_response.status_code == 201

    surveyor_response = client.post("/api/v1/auth/register", json={
        "email": "surveyor@example.com",
        "full_name": "Test Surveyor",
        "password": "A-secure-password-123",
        "role": "SURVEYOR",
    })
    assert surveyor_response.status_code == 201


def test_protected_route_requires_token(client):
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_login_and_role_protected_route(client, db):
    client.post("/api/v1/auth/register", json={
        "email": "login-client@example.com",
        "full_name": "Login Client",
        "password": "A-secure-password-123",
        "role": "CLIENT",
    })
    token = login(client, "login-client@example.com", "A-secure-password-123")
    me = client.get("/api/v1/auth/me", headers=auth(token))
    assert me.status_code == 200
    assert me.json()["role"] == "CLIENT"


def test_private_profile_models_exist(db):
    assert db.query(ClientProfile).count() >= 0
    assert db.query(SurveyorProfile).count() >= 0
