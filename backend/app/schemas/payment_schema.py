from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class PaymentCreate(BaseModel):
    sender: str = Field(min_length=2, max_length=120)
    receiver: str = Field(min_length=2, max_length=120)
    amount: float = Field(gt=0, le=1000000)
    idempotency_key: str = Field(min_length=6, max_length=100)

class PaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    sender: str
    receiver: str
    amount: float
    status: str
    idempotency_key: str
    created_at: datetime
