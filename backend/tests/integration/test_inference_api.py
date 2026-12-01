def test_inference_not_ready(client):
    response = client.post(
        "/api/inference",
        json={
            "prompt": "Explain AI"
        }
    )

    assert response.status_code == 501

    data = response.json()

    assert data["success"] is False

    assert (
        data["error"]["code"]
        == "INFERENCE_NOT_READY"
    )


def test_empty_prompt(client):
    response = client.post(
        "/api/inference",
        json={
            "prompt": ""
        }
    )

    assert response.status_code == 422

    assert (
        response.json()["error"]["code"]
        == "VALIDATION_ERROR"
    )


def test_missing_prompt(client):
    response = client.post(
        "/api/inference",
        json={}
    )

    assert response.status_code == 422


def test_invalid_modality(client):
    response = client.post(
        "/api/inference",
        json={
            "prompt": "Hello",
            "modality": "VIDEO"
        }
    )

    assert response.status_code == 422


def test_negative_budget(client):
    response = client.post(
        "/api/inference",
        json={
            "prompt": "Hello",
            "constraints": {
                "max_cost_usd": -1
            }
        }
    )

    assert response.status_code == 422


def test_invalid_latency_constraint(client):
    response = client.post(
        "/api/inference",
        json={
            "prompt": "Hello",
            "constraints": {
                "max_latency_seconds": 0
            }
        }
    )

    assert response.status_code == 422


def test_whitespace_prompt(client):
    response = client.post(
        "/api/inference",
        json={
            "prompt": "    "
        }
    )

    assert response.status_code == 422