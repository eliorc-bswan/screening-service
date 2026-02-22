from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    """Standard error response returned by the global error handler."""

    error: str
    code: int


class PaginationParams(BaseModel):
    """Shared pagination query parameters."""

    limit: int = Field(default=10, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)
