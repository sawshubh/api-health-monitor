from datetime import datetime
from pydantic import BaseModel, ConfigDict

class APICheckResultResponse(BaseModel):
    id: int
    name: str
    endpoint: str
    response_status: int | None
    response_type: str | None
    response_time_ms: float | None
    is_healthy: bool
    error: str | None
    checked_at: datetime

    # Allows Pydantic to read ORM attributes directly from SQLAlchemy objects
    model_config = ConfigDict(from_attributes=True)