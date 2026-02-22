"""Authentication dependency.

TBD: Replace this placeholder with a real auth provider (JWT, Clerk, Auth0, etc.).
Currently only checks for the presence of an Authorization header.
"""
from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.exceptions.base import UnauthorizedException

_bearer_scheme = HTTPBearer(auto_error=False)


async def verify_auth(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
) -> str:
    """Validate the incoming request's authorization.

    Parameters
    ----------
    credentials : HTTPAuthorizationCredentials | None
        Bearer token extracted by FastAPI's HTTPBearer scheme.

    Returns
    -------
    str
        The raw token string (for downstream use).

    Raises
    ------
    UnauthorizedException
        If no Authorization header is present.
    """
    if credentials is None:
        raise UnauthorizedException("Missing or invalid Authorization header")

    # TBD: Decode and verify the token (JWT signature, expiry, claims, etc.)
    return credentials.credentials
