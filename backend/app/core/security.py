
import os
import secrets
import time
from collections import deque

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse


class AccessProtectionMiddleware(BaseHTTPMiddleware):

    def __init__(self, app):
        super().__init__(app)

        self.password = os.getenv("APP_ACCESS_PASSWORD", "")
        self.demo_mode = (
            os.getenv("DEMO_MODE", "false").lower() == "true"
        )

        if self.demo_mode:
            if os.getenv("DATABASE_URL") not in {
                "sqlite:////tmp/memorymesh-demo.db",
                "sqlite:///./memorymesh-demo.db"
            }:
                raise RuntimeError(
                    "Demo mode requires an isolated demo database."
                )

        elif not self.password:
            raise RuntimeError(
                "APP_ACCESS_PASSWORD must be configured."
            )

        self.public_paths = {
            "/",
            "/api/health"
        }

        self.demo_requests = deque()
        self.demo_writes = deque()

        self.request_limit = 600
        self.write_limit = 60
        self.window = 3600

    def rate_limit(self, request):

        now = time.monotonic()

        for queue in (self.demo_requests, self.demo_writes):
            while queue and now - queue[0] >= self.window:
                queue.popleft()

        is_write = request.method in {
            "POST", "PUT", "PATCH", "DELETE"
        }

        if len(self.demo_requests) >= self.request_limit:
            return False

        if is_write and len(self.demo_writes) >= self.write_limit:
            return False

        self.demo_requests.append(now)

        if is_write:
            self.demo_writes.append(now)

        return True

    async def dispatch(self, request: Request, call_next):

        if (
            request.method == "OPTIONS"
            or request.url.path in self.public_paths
        ):
            return await call_next(request)

        # Public demo deployment only
        if self.demo_mode:

            if not request.url.path.startswith("/api/"):
                return JSONResponse(
                    status_code=403,
                    content={"detail": "Unavailable in demo mode"}
                )

            if not self.rate_limit(request):
                return JSONResponse(
                    status_code=429,
                    content={
                        "detail": "Demo usage limit reached. Try again later."
                    }
                )

            return await call_next(request)

        # Existing owner authentication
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
