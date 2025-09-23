# Custom RAG Coach — Monorepo

A minimal, clean **RAG (Retrieval-Augmented Generation)** chatbot to answer questions from **YouTube transcripts**.  
This repository contains **a Python backend (FastAPI + FAISS + Mistral API)** and **a React frontend (Vite + Tailwind v4)**.

---

## ✨ Features

- **Ingest** `.txt` files (transcripts) → clean → **chunk** (with overlap).
- **Embeddings** using `all-MiniLM-L6-v2` (fast + high quality).
- **FAISS vector index** for similarity search (cosine/IP).
- **Retrieval** top-k with similarity scores.
- **LLM generation** via **Mistral API** (pay-as-you-go).  
  👉 **No local fallback model**.
- **FastAPI backend**:  
  - `POST /chat` (single response)  
  - `GET /chat/stream` (SSE streaming)
- **Minimal UI** in React, styled chat bubbles, **live streaming**, **markdown rendering**.
- **Config** via `.env` (backend) and `VITE_API_URL` (frontend).

---

## 🧭 Architecture

├─ backend/
│ ├─ src/
│ │ ├─ config.py # paths, models, chunk sizes, thresholds
│ │ ├─ ingest.py # parse/clean/chunk + FAISS index
│ │ ├─ rag_cli.py # CLI Q&A (local test)
│ │ ├─ llm.py # Mistral API wrapper
│ │ └─ api.py # FastAPI (REST + SSE)
│ ├─ data/
│ │ ├─ processed/ # chunks.jsonl (mapping)
│ │ └─ index/ # index.faiss + meta.json
│ ├─ transcriptions_videos/ # your .txt transcripts
│ ├─ requirements.txt
│ └─ .env
└─ frontend/
├─ src/
│ ├─ api.ts # client for REST/SSE
│ ├─ components/ # Chat, MessageBubble, ChatInput
│ ├─ App.tsx, main.tsx, index.css
├─ package.json, vite.config, …
└─ .env


---

## ✅ Requirements

- **Python** 3.11+  
- **Node** 18+ (or 20+) and **npm** 9+  
- A **Mistral API key** (pay-as-you-go)  
- On Windows: **PowerShell** is recommended

---

## ⚙️ Backend Setup

1) **Create and activate venv**
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2) **Install dependencies**:
```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```
3) **.env (in backend/)**:
```powershell
MISTRAL_API_KEY=mi_xxx_your_key_here
MISTRAL_MODEL=mistral-small-latest
FORCE_API_ONLY=true

# Optional: CORS for frontend dev
CORS_ALLOW_ORIGINS=http://localhost:5173
```

4) **Add transcripts**
```powershell
Drop your .txt files into backend/transcriptions_videos/.
```
5) **Ingest + build FAISS index**:
```powershell
python -m src.ingest
```

6) **Quick test (CLI)**:
```powershell
python -m src.rag_cli "Give me 5 healthy high-protein breakfast ideas." --top-k 8 --threshold 0.08
```

7) **Run FastAPI server**:
```powershell
python -m uvicorn src.api:app --reload --port 8000
```


## 🖥️ Frontend Setup

1) **Install**:

```powershell
cd frontend
npm install
```


2) **.env (in frontend/)**:
```powershell
VITE_API_URL=http://localhost:8000
```

3) **Run dev server**:
```powershell
npm run dev
# → http://localhost:5173
```

## 🔌 API Endpoints

```powershell
POST /chat
```
# Request
```powershell
{
  "question": "Your question here",
  "top_k": 5,
  "threshold": 0.05,
  "strict": false
}
```

# Response
```powershell
{
  "answer": "…",
  "sources": [
    {"source":"video1.txt","local_chunk_id":3,"score":0.63,"text":"…"}
  ]
}
```
```powershell
GET /chat/stream?question=...
```
- SSE (Server-Sent Events)
- Sends multiple ```powershell data: { "delta": "…" }``` messages, then finishes with:
```powershell data: { "done": true, "answer": "…", "sources": [...] }```



## 🎨 Frontend UI

Built with **React** + **Vite** + **Tailwind v4**.

Minimal **chat interface**:

Chat bubbles (indigo = user, white = assistant)

**Markdown rendering** (lists, bold…)

Sticky input, auto-scroll, **live streaming via SSE**

Sources are hidden by default.

## 🚀 Deployment

- **Backend**:

Run with ```powershell uvicorn src.api:app``` (behind Nginx/Gunicorn)

Use ```powershell--host 0.0.0.0``` to expose

Configure ```powershell.env``` on server

- **Frontend**:

Build with ```npm run build``` → deploy ```dist/``` to Netlify/Vercel/Nginx

Ensure ```VITE_API_URL``` points to your public backend




# Enjoy 🚀
