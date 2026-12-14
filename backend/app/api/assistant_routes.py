from datetime import datetime
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories.transaction_repository import TransactionRepository
from app.services.fraud_detection_service import FraudDetectionService
from app.services.rag_service import retrieve_documents
from app.services.groq_service import GroqService
from app.utils.security import get_current_user

router = APIRouter(prefix="/assistant", tags=["AI Assistant"])

class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=1500)

def _transaction_context(transactions):
    rows = []
    for t in transactions:
        rows.append({
            "transaction_id": t.transaction_id,
            "amount": float(t.amount),
            "status": t.status,
            "sender": t.sender,
            "receiver": t.receiver,
            "created_at": t.created_at.isoformat() if t.created_at else None,
        })
    return rows

@router.get("/fraud-insights")
def fraud_insights(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    transactions = TransactionRepository(db).list_for_user(current_user.id)
    return FraudDetectionService().analyze(transactions)

@router.post("/chat")
def assistant_chat(
    payload: ChatRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    transactions = TransactionRepository(db).list_for_user(current_user.id)
    facts = _transaction_context(transactions)
    try:
        docs = retrieve_documents(payload.question)
        fraud = FraudDetectionService().analyze(transactions)
        service = GroqService()
        answer = service.answer(
            payload.question,
            transaction_context=str({"transactions": facts, "fraud_insights": fraud}),
            retrieved_context=docs,
        )
        return {"answer": answer, "retrieved_sources": ["payment_faq.md", "fraud_policies.md"]}
    except Exception as exc:
        # Do not expose provider keys or internal exception details to clients.
        raise HTTPException(status_code=503, detail="AI assistant is temporarily unavailable. Check backend configuration and logs.") from exc
