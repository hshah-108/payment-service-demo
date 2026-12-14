from datetime import datetime
from pydantic import BaseModel, ConfigDict

class TransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    transaction_id: str
    payment_id: int
    sender: str
    receiver: str
    amount: float
    status: str
    created_at: datetime
