from app.core.exceptions import error_response


class RequestBodyLimitMiddleware:

    JSON_LIMIT = 256 * 1024

    UPLOAD_LIMIT = 12 * 1024 * 1024

    UPLOAD_PATHS = {
        "/api/documents",
        "/api/inference/multimodal"
    }

    def __init__(self, app):

        self.app = app

    async def reject(self, scope, receive, send):

        response = error_response(
            status_code=413,
            code="REQUEST_TOO_LARGE",
            message="Request body exceeds the allowed size"
        )

        await response(scope, receive, send)

    async def __call__(self, scope, receive, send):

        if (
            scope["type"] != "http"
            or scope["method"] not in {
                "POST",
                "PUT",
                "PATCH"
            }
        ):

            await self.app(scope, receive, send)

            return

        path = scope["path"].rstrip("/")

        limit = (
            self.UPLOAD_LIMIT
            if path in self.UPLOAD_PATHS
            else self.JSON_LIMIT
        )

        headers = dict(
            scope.get("headers", [])
        )

        content_length = headers.get(
            b"content-length"
        )

        if content_length is not None:

            try:

                declared_size = int(
                    content_length
                )

                if declared_size < 0:
                    raise ValueError

            except ValueError:

                response = error_response(
                    status_code=400,
                    code="INVALID_CONTENT_LENGTH",
                    message="Invalid request content length"
                )

                await response(
                    scope,
                    receive,
                    send
                )

                return

            if declared_size > limit:

                await self.reject(
                    scope,
                    receive,
                    send
                )

                return

        chunks = []

        received_size = 0

        while True:

            message = await receive()

            if message["type"] == "http.disconnect":
                return

            if message["type"] != "http.request":
                continue

            chunk = message.get("body", b"")

            received_size += len(chunk)

            if received_size > limit:

                await self.reject(
                    scope,
                    receive,
                    send
                )

                return

            chunks.append(chunk)

            if not message.get("more_body", False):
                break

        body = b"".join(chunks)

        chunks.clear()

        delivered = False

        async def replay_receive():

            nonlocal delivered

            if not delivered:

                delivered = True

                return {
                    "type": "http.request",
                    "body": body,
                    "more_body": False
                }

            return await receive()

        await self.app(
            scope,
            replay_receive,
            send
        )