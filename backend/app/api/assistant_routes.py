import os
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.repositories.transaction_repository import TransactionRepository
from app.services.fraud_detection_service import FraudDetectionService
from app.services.assistant_service import AssistantService
from app.utils.security import get_current_user

router = APIRouter(prefix="/assistant", tags=["AI Assistant"])

class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)


def get_user_transactions(db, user_id):
    return TransactionRepository(db).list_for_user(user_id)

@router.get("/fraud-insights")
def fraud_insights(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    transactions = get_user_transactions(db, current_user.id)
    return FraudDetectionService().analyze(transactions)

@router.post("/chat")
def assistant_chat(payload: ChatRequest, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(status_code=503, detail="AI assistant is not configured. Set OPENAI_API_KEY on the backend.")
    transactions = get_user_transactions(db, current_user.id)
    report = FraudDetectionService().analyze(transactions)
    try:
        return AssistantService().answer(payload.question, transactions, report)
    except Exception as exc:
        # Avoid exposing provider credentials or internal exception details.
        raise HTTPException(status_code=502, detail="The AI assistant could not complete the request. Check backend logs.") from exc
