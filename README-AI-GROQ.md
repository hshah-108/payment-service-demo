# Groq + RAG + Fraud Insights integration

This integration adds an AI transaction assistant to the existing Payment Service Demo while retaining the existing JWT authentication, payment, and transaction APIs.

## Features
- `POST /assistant/chat`: Groq answers questions using retrieved payment-policy documents and the authenticated user's transaction data.
- `GET /assistant/fraud-insights`: transparent heuristic flags for unusually large amounts, rapid transactions, and repeated failures.
- ChromaDB stores the Markdown knowledge base. `sentence-transformers/all-MiniLM-L6-v2` creates embeddings locally; no paid embeddings API is used.

## Local setup (Mac)

From the repository root:

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Create a Groq API key in the Groq Console and put it in `backend/.env` as `GROQ_API_KEY`. Keep `.env` private and never commit it. The default model is `openai/gpt-oss-20b`; you can change `GROQ_MODEL` to another model currently enabled for your account.

Run the API from the backend directory:

```bash
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`, log in through the frontend to obtain a token, then use Swagger's Authorize control with the bearer token. Test `GET /assistant/fraud-insights` and `POST /assistant/chat`.

The first RAG request downloads the sentence-transformer model and embeds the Markdown knowledge-base files into `./chroma_data`. This can take a few minutes and needs outbound network access. Subsequent requests reuse the persisted collection and cached model in that running process.

## Render deployment
- Keep Root Directory `backend` and the existing build/start commands.
- Add `GROQ_API_KEY`, `GROQ_MODEL`, `LOCAL_EMBEDDING_MODEL`, and `CHROMA_PERSIST_DIRECTORY` to Render Environment. Never put the Groq key in frontend/Vercel environment variables.
- For persistence across Render restarts/redeployments, attach a persistent disk and set `CHROMA_PERSIST_DIRECTORY` to a directory on that disk, such as `/var/data/chroma_data`. Without persistent storage, ChromaDB may be lost when the instance is replaced.
- The sentence-transformer model is downloaded at runtime on first use; monitor Render memory and disk limits.

## Vercel deployment
- Keep Root Directory `frontend`. The browser calls the FastAPI backend through `VITE_API_BASE_URL`; no Groq key belongs in Vercel.

## Safety and limitations
- Fraud flags are heuristics, not proof of fraud or a trained fraud classifier. They are for review only.
- The current transaction schema does not provide merchant category, IP address, device ID, or location, so those patterns cannot be assessed.
- The LLM receives the authenticated user's transaction facts and retrieved policy text. These facts are sent to Groq for inference. Use synthetic/demo data unless provider terms, privacy controls, and applicable consent/legal requirements have been reviewed.
- AI must not automatically block or reverse payments.
- Groq free access is rate-limited; quotas and model availability can change. Check your account's limits and the current model list before deployment.
