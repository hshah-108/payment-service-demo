import os
from groq import Groq

class GroqService:
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError("Set GROQ_API_KEY in the backend environment.")
        self.client = Groq(api_key=api_key)
        self.model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

    def answer(self, question: str, transaction_context: str, retrieved_context: str) -> str:
        system_prompt = """You are a careful payment transaction assistant.
Answer only from the supplied transaction facts and retrieved policy documents.
Do not invent transactions, merchants, locations, or causes. Distinguish detected
anomalies from confirmed fraud. Do not decide to block or approve payments.
If evidence is insufficient, say so. Never reveal information about another user."""
        user_prompt = f"""RETRIEVED PAYMENT DOCUMENTS:
{retrieved_context or "No matching policy documents were retrieved."}

AUTHENTICATED USER TRANSACTION FACTS:
{transaction_context or "No transaction history is available."}

USER QUESTION:
{question}"""
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
            max_completion_tokens=800,
        )
        return (completion.choices[0].message.content or "").strip()
