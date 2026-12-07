import os
import secrets

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse


class AccessProtectionMiddleware(BaseHTTPMiddleware):

    def __init__(self, app):
        super().__init__(app)

        self.password = os.getenv(
            "APP_ACCESS_PASSWORD", ""
        )

        if not self.password:
            raise RuntimeError(
                "APP_ACCESS_PASSWORD must be configured."
            )

        self.public_paths = {
            "/",
            "/api/health"
        }

    async def dispatch(self, request: Request, call_next):

        if (
            request.method == "OPTIONS"
            or request.url.path in self.public_paths
        ):
            return await call_next(request)

        authorization = request.headers.get(
            "Authorization", ""
        )

        scheme, _, token = authorization.partition(" ")

        authorized = (
            scheme.lower() == "bearer"
            and secrets.compare_digest(
                token.encode("utf-8"),
                self.password.encode("utf-8")
            )
        )

        if not authorized:
            return JSONResponse(
                status_code=401,
                content={
                    "detail": "Unauthorized access"
                },
                headers={
                    "WWW-Authenticate": "Bearer"
                }
            )

        return await call_next(request)