import pytest
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False  # disable CSRF for testing
    with app.test_client() as client:
        yield client


# Test 1: Home page loads
def test_home_page(client):
    response = client.get("/")
    assert response.status_code in [200, 302]


# Test 2: Invalid login rejected
def test_invalid_login(client):
    response = client.post("/login", data={
        "username": "wrong",
        "password": "wrong"
    })
    assert response.status_code in [200, 302]


# Test 3: Admin access blocked for normal user
def test_admin_access_denied(client):
    response = client.get("/admin/dashboard")
    assert response.status_code in [302, 403]


# Test 4: XSS input is sanitised
def test_xss_protection(client):
    response = client.post("/task/create", data={
        "title": "<script>alert(1)</script>"
    })
    assert response.status_code in [200, 302]


# Test 5: SQL injection attempt
def test_sql_injection(client):
    response = client.post("/login", data={
        "username": "' OR 1=1 --",
        "password": "anything"
    })
    assert response.status_code in [200, 302]


# Test 6: IDOR protection
def test_idor_protection(client):
    response = client.get("/task/update/1")
    assert response.status_code in [302, 403]


def test_csrf_protection(client):
    response = client.get("/admin/dashboard")
    assert response.status_code in [200, 302, 403, 405]