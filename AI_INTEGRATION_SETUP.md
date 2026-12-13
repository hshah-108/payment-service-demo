# AI + RAG + Fraud Insights integration

This branch adds authenticated per-user transaction analysis, a rule-based anomaly report, an OpenAI assistant, and document RAG backed by ChromaDB.

## Local setup

1. Backend: `cd backend && python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt`
2. Set `OPENAI_API_KEY` in your shell or backend environment. Optional: `OPENAI_MODEL` (defaults to `gpt-4.1-mini`) and `CHROMA_PERSIST_DIRECTORY` (defaults to `./chroma_data`). Never commit `.env` or API keys.
3. Start backend from `backend`: `uvicorn app.main:app --reload`
4. Frontend: from `frontend`, run `npm install && npm run dev`; set `VITE_API_BASE_URL=http://localhost:8000` in `frontend/.env.local` if needed.
5. Log in. The Fraud & Spending Insights and AI Transaction Assistant sections appear below payment/transaction history.

## Render

Keep the backend service Root Directory `backend`, Build Command `pip install -r requirements.txt`, and Start Command `uvicorn app.main:app --host 0.0.0.0 --port $PORT`. Add `OPENAI_API_KEY`, `OPENAI_MODEL`, and a strong `PAYMENT_JWT_SECRET` in Render Environment. Chroma uses local persistence by default; on Render, configure a persistent disk mounted at a stable path and set `CHROMA_PERSIST_DIRECTORY` to that path if you need the vector index to survive deploys. Otherwise the small knowledge base is re-embedded as needed after a fresh instance.

## Vercel

Keep Root Directory `frontend`, Vite build `npm run build`, output `dist`. Set `VITE_API_BASE_URL` to `https://payment-service-demo-3miv.onrender.com` and redeploy.

## Safety and limitations

- Transaction records are filtered by the authenticated user's ID before being passed to the assistant.
- Rule-based findings are signals for review, not a determination of fraud and do not block or reverse payments.
- The initial model only has amount, status, sender/receiver and timestamp. It cannot analyze IP, device, location, merchant category, or card velocity signals that are not stored.
- The knowledge base documents are starter guidance, not legal or issuer policy.
- OpenAI API usage is billable. Do not send card numbers, passwords, access tokens, or other payment credentials to the model.
