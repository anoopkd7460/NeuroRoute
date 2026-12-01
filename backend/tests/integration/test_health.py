def test_root_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["service"] == "NeuroRoute"


def test_health_endpoint(client):
    response = client.get("/api/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert data["service"] == "NeuroRoute"
    assert "timestamp" in data


def test_swagger_documentation(client):
    response = client.get("/docs")

    assert response.status_code == 200


def test_openapi_schema(client):
    response = client.get("/openapi.json")

    assert response.status_code == 200

    paths = response.json()["paths"]

    assert "/api/health" in paths
    assert "/api/inference" in paths


def test_unknown_endpoint(client):
    response = client.get("/unknown-route")

    assert response.status_code == 404
    assert response.json()["success"] is False


def test_cors_headers(client):
    response = client.get(
        "/api/health",
        headers={
            "Origin": "http://localhost:5173"
        }
    )

    assert response.headers[
        "access-control-allow-origin"
    ] == "http://localhost:5173"


def test_disallowed_cors_origin(client):
    response = client.get(
        "/api/health",
        headers={
            "Origin": "https://untrusted.example"
        }
    )

    assert "access-control-allow-origin" not in response.headers