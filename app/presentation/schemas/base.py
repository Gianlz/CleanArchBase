from pydantic import BaseModel, Field, ConfigDict


class ResponseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str = Field(..., description="Unique identifier")
    message: str | None = None


class ErrorDetail(BaseModel):
    field: str
    message: str


class ErrorResponse(BaseModel):
    error: str
    code: str
    details: dict | None = None
    validation_errors: list[ErrorDetail] = []


class SuccessResponse(BaseModel):
    data: dict | list | None = None
    message: str | None = None


class PaginatedResponse(BaseModel):
    data: list
    total: int
    page: int
    page_size: int
    total_pages: int
