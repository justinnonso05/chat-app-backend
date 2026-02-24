from typing import Any, Optional, Generic, TypeVar
from pydantic import BaseModel

T = TypeVar('T')

class SuccessResponse(BaseModel, Generic[T]):
    status: str = "success"
    message: str
    data: Optional[T] = None

class ErrorResponse(BaseModel):
    status: str = "error"
    message: str
    details: Optional[Any] = None

def success_response(message: str, data: Any = None) -> dict:
    return {"status": "success", "message": message, "data": data}

def error_response(message: str, details: Any = None) -> dict:
    return {"status": "error", "message": message, "details": details}
