from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from auth.oauth import get_current_user
from database.database import get_db
from sqlalchemy.orm import Session
import time
import logging

logger = logging.getLogger(__name__)

class AuthMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive)

        # Skip auth for certain endpoints
        public_paths = [
            "/api/users/register",
            "/api/users/login",
            "/docs",
            "/redoc",
            "/openapi.json",
            "/"
        ]

        if any(request.url.path.startswith(path) for path in public_paths):
            await self.app(scope, receive, send)
            return

        # Check for authorization header
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            response = JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Authorization header missing or invalid"}
            )
            await response(scope, receive, send)
            return

        # Validate token
        token = auth_header.split(" ")[1]
        try:
            # Get user from token
            user_data = await self._get_user_from_token(token)
            # Add user to request state
            scope["user"] = user_data
        except Exception as e:
            logger.error(f"Token validation error: {e}")
            response = JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Invalid or expired token"}
            )
            await response(scope, receive, send)
            return

        await self.app(scope, receive, send)

    async def _get_user_from_token(self, token: str):
        """Extract user data from JWT token"""
        from auth.jwt_handler import verify_token
        from fastapi import HTTPException, status

        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

        payload = verify_token(token, credentials_exception)
        email: str = payload.get("sub")
        user_id: int = payload.get("user_id")

        if email is None or user_id is None:
            raise credentials_exception

        return {"email": email, "user_id": user_id}