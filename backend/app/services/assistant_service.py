import os
from openai import OpenAI
from app.services.rag_service import RAGService


class AssistantService:
    def __init__(self):
        self.client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        self.rag = RAGService()

    def answer(self, question, transactions, fraud_report):
        context = self.rag.retrieve(question)
        tx_context = [{"transaction_id": t.transaction_id, "amount": float(t.amount),
                       "status": t.status, "sender": t.sender, "receiver": t.receiver,
                       "created_at": t.created_at.isoformat()} for t in transactions[:100]]
        prompt = (
            "You are a careful payment transaction assistant. Answer only using supplied user transaction data "
            "and retrieved policy documents. Do not claim a transaction is fraudulent; describe signals and recommend review. "
            "Do not reveal secrets or other users' data. If data is insufficient, say so.\n\n"
            f"Retrieved payment documentation: {context}\n\n"
            f"Authenticated user's recent transactions (up to 100): {tx_context}\n\n"
            f"Rule-based anomaly report: {fraud_report}\n\nQuestion: {question}"
        )
        response = self.client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            input=prompt
        )
        return {"answer": response.output_text, "sources": sorted({x["source"] for x in context})}
