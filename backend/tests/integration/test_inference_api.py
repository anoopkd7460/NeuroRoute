from unittest.mock import MagicMock

import pytest

from app.api.schemas.inference import (
    ExecutionStatus
)
from app.services.inference_service import (
    get_inference_service
)
from app.workflow.state import WorkflowResult


@pytest.fixture
def mock_service(client):
    service = MagicMock()

    service.execute.return_value = WorkflowResult(
        success=True,
        execution_id="test-execution",
        status=ExecutionStatus.SUCCESS,
        answer="Artificial intelligence is AI.",
        route="FAST",
        selected_model="test-fast"
    )

    client.app.dependency_overrides[
        get_inference_service
    ] = lambda: service

    try:
        yield service

    finally:
        client.app.dependency_overrides.pop(
            get_inference_service,
            None
        )


def test_valid_inference_request(
    client,
    mock_service
):
    response = client.post(
        "/api/inference",
        json={
            "prompt": "What is AI?"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["status"] == "SUCCESS"
    assert data["answer"]
    assert data["execution_id"]

    mock_service.execute.assert_called_once()


def test_empty_prompt(client, mock_service):
    response = client.post(
        "/api/inference",
        json={
            "prompt": ""
        }
    )

    assert response.status_code == 422
    mock_service.execute.assert_not_called()


def test_missing_prompt(client, mock_service):
    response = client.post(
        "/api/inference",
        json={}
    )

    assert response.status_code == 422
    mock_service.execute.assert_not_called()


def test_invalid_modality(client, mock_service):
    response = client.post(
        "/api/inference",
        json={
            "prompt": "Hello",
            "modality": "INVALID"
        }
    )

    assert response.status_code == 422
    mock_service.execute.assert_not_called()


def test_negative_budget(client, mock_service):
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
    mock_service.execute.assert_not_called()


def test_invalid_latency(client, mock_service):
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
    mock_service.execute.assert_not_called()


def test_whitespace_prompt(client, mock_service):
    response = client.post(
        "/api/inference",
        json={
            "prompt": "     "
        }
    )

    assert response.status_code == 422
    mock_service.execute.assert_not_called()


@pytest.mark.parametrize(
    "requested_tokens,expected_status,expected_tokens",
    [
        (None, 200, 512),
        (512, 200, 512),
        (1000, 200, 1000),
        (1024, 400, None),
    ]
)
def test_vision_api_token_constraints(
    client,
    mock_service,
    requested_tokens,
    expected_status,
    expected_tokens
):

    from io import BytesIO
    from PIL import Image

    buffer = BytesIO()

    Image.new(
        "RGB",
        (128, 128),
        "red"
    ).save(buffer, format="PNG")

    data = {
        "prompt": "Describe this image",
        "modality": "IMAGE"
    }

    if requested_tokens is not None:
        data["max_output_tokens"] = str(requested_tokens)

    response = client.post(
        "/api/inference/multimodal",
        data=data,
        files={
            "file": (
                "sample.png",
                buffer.getvalue(),
                "image/png"
            )
        }
    )

    assert response.status_code == expected_status

    if expected_status == 200:

        request = mock_service.execute.call_args.args[0]

        assert request.constraints.max_output_tokens == expected_tokens

    else:

        mock_service.execute.assert_not_called()
