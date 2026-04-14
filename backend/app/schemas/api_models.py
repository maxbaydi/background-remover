from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    version: str


class ModelInfo(BaseModel):
    id: str
    name: str


class ModelsListResponse(BaseModel):
    models: list[ModelInfo]
    default_model: str


class ErrorResponse(BaseModel):
    error: str
    code: str
    detail: str | None = None


class ProcessingResponse(BaseModel):
    model_used: str
    output_format: str
    original_size: list[int]
    processing_time_ms: int
