from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.transaction_schema import TransactionResponse
from app.services.transaction_service import TransactionService
from app.utils.security import get_current_user

router = APIRouter(prefix="/transactions", tags=["Transactions"])

@router.get("/", response_model=list[TransactionResponse])
def list_transactions(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return TransactionService(TransactionRepository(db)).list_transactions(current_user.id)

@router.get("/{transaction_id}", response_model=TransactionResponse)
def get_transaction(transaction_id: str, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    transaction = TransactionService(TransactionRepository(db)).get_transaction(transaction_id, current_user.id)
    if transaction is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction

@router.get("/{transaction_id}/status")
def get_transaction_status(transaction_id: str, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    transaction = TransactionService(TransactionRepository(db)).get_transaction(transaction_id, current_user.id)
    if transaction is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return {"transaction_id": transaction.transaction_id, "status": transaction.status}
