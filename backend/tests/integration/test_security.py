import pytest

from unittest.mock import AsyncMock

from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from app.core.security import RequestBodyLimitMiddleware

from app.main import create_app


@pytest.fixture
def client():

    application = FastAPI()

    application.add_middleware(
        RequestBodyLimitMiddleware
    )

    @application.post("/api/inference")
    async def inference(request: Request):

        return {
            "size": len(await request.body())
        }

    @application.post("/api/documents")
    async def documents(request: Request):

        return {
            "size": len(await request.body())
        }

    @application.get("/api/health")
    async def health():

        return {"status": "healthy"}

    with TestClient(application) as test_client:

        yield test_client


def test_normal_request_allowed(client):

    response = client.post(
        "/api/inference",
        json={"prompt": "Hello"}
    )

    assert response.status_code == 200

    assert response.json()["size"] > 0


def test_oversized_json_rejected(client):

    content = b"x" * (
        RequestBodyLimitMiddleware.JSON_LIMIT + 1
    )

    response = client.post(
        "/api/inference",
        content=content
    )

    assert response.status_code == 413

    assert response.json()["error"]["code"] == (
        "REQUEST_TOO_LARGE"
    )


def test_exact_json_limit_allowed(client):

    content = b"x" * (
        RequestBodyLimitMiddleware.JSON_LIMIT
    )

    response = client.post(
        "/api/inference",
        content=content
    )

    assert response.status_code == 200

    assert response.json()["size"] == (
        RequestBodyLimitMiddleware.JSON_LIMIT
    )


def test_upload_has_separate_limit(client):

    content = b"x" * (1024 * 1024)

    response = client.post(
        "/api/documents",
        content=content
    )

    assert response.status_code == 200

    assert response.json()["size"] == len(content)


def test_oversized_upload_rejected(client):

    content = b"x" * (
        RequestBodyLimitMiddleware.UPLOAD_LIMIT + 1
    )

    response = client.post(
        "/api/documents",
        content=content
    )

    assert response.status_code == 413


def test_health_endpoint_unaffected(client):

    response = client.get("/api/health")

    assert response.status_code == 200

    assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_streamed_body_limit_enforced():

    downstream = AsyncMock()

    middleware = RequestBodyLimitMiddleware(
        downstream
    )

    scope = {
        "type": "http",
        "method": "POST",
        "path": "/api/inference",
        "headers": []
    }

    receive = AsyncMock(
        side_effect=[
            {
                "type": "http.request",
                "body": b"x" * (
                    middleware.JSON_LIMIT
                ),
                "more_body": True
            },
            {
                "type": "http.request",
                "body": b"x",
                "more_body": False
            }
        ]
    )

    send = AsyncMock()

    await middleware(
        scope,
        receive,
        send
    )

    downstream.assert_not_called()

    messages = [
        call.args[0]
        for call in send.call_args_list
    ]

    assert messages[0]["status"] == 413


def test_production_app_body_limit():

    application = create_app()

    with TestClient(application) as client:

        response = client.post(
            "/api/inference",
            content=b"x" * (
                RequestBodyLimitMiddleware.JSON_LIMIT + 1
            ),
            headers={
                "Origin": "http://localhost:5173"
            }
        )

    assert response.status_code == 413

    assert response.headers.get(
        "access-control-allow-origin"
    ) == "http://localhost:5173"