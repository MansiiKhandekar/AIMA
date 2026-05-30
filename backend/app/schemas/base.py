"""
Shared Pydantic base schemas and response wrappers.
"""
from datetime import datetime
from typing import Generic, List, Optional, TypeVar

from pydantic import BaseModel, ConfigDict

T = TypeVar("T")


class AMIABaseModel(BaseModel):
    """Base for all AMIA schemas — enables ORM mode globally."""
    model_config = ConfigDict(from_attributes=True)


class PaginatedResponse(AMIABaseModel, Generic[T]):
    """Generic paginated response wrapper."""
    items: List[T]
    total: int
    limit: int
    offset: int


class APIResponse(AMIABaseModel, Generic[T]):
    """Standard API response envelope."""
    success: bool = True
    data: Optional[T] = None
    message: Optional[str] = None


class ErrorResponse(AMIABaseModel):
    success: bool = False
    error: str
    detail: Optional[str] = None
