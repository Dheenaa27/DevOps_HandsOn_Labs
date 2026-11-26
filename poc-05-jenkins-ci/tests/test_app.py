from app.main import app


def test_home():
    client = app.test_client()
    response = client.get("/")

    assert response.status_code == 200
    assert response.get_json()["status"] == "success"
    assert response.get_json()["message"] == \
        "POC 05 - Jenkins CI Pipeline"


def test_health():
    client = app.test_client()
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"


def test_invalid_endpoint():
    client = app.test_client()
    response = client.get("/invalid")

    assert response.status_code == 404
