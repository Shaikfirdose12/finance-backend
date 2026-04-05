import time
import logging
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("rbac_audit")
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s")


class RBACLoggingMiddleware(BaseHTTPMiddleware):
    """
    Sits in front of every request and writes an audit line.
    It doesn't block anything — the actual permission checks happen
    inside require_roles() in core/dependencies.py.

    What this logs:
      - HTTP method and path
      - Which user made the request (pulled from the JWT if present)
      - Their role
      - How long the request took
      - The response status code

    This gives you a full paper trail without touching any router logic.
    """

    async def dispatch(self, request: Request, call_next):
        start = time.time()

        # Try to pull user identity from the request state.
        # FastAPI's dependency injection runs after middleware,
        # so we read from request.state which routers can populate.
        user_email = getattr(request.state, "user_email", "anonymous")
        user_role = getattr(request.state, "user_role", "none")

        response = await call_next(request)

        duration_ms = round((time.time() - start) * 1000, 2)

        logger.info(
            f"{request.method} {request.url.path} | "
            f"user={user_email} role={user_role} | "
            f"status={response.status_code} | "
            f"took={duration_ms}ms"
        )

        return response