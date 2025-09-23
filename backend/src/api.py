import os
import json
from typing import List, Dict, Tuple, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from . import config
from .llm import Generator

app = FastAPI(title="Custom RAG Coach API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ALLOW_ORIGINS", "http://localhost:5173").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_index = None
_chunks: List[Dict] = []
_meta: Dict = {}
_embed_model: Optional[SentenceTransformer] = None

def _load_chunks_jsonl(path: str) -> List[Dict]:
    items = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                items.append(json.loads(line))
    return items

def boot():
    global _index, _meta, _chunks, _embed_model
    if _index is not None:
        return
    if not os.path.exists(config.FAISS_INDEX) or not os.path.exists(config.CHUNKS_JSONL):
        raise RuntimeError("Index missing. Run: python -m src.ingest")
    _index = faiss.read_index(config.FAISS_INDEX)
    _meta = json.load(open(config.META_JSON, "r", encoding="utf-8"))
    _chunks = _load_chunks_jsonl(config.CHUNKS_JSONL)
    _embed_model = SentenceTransformer(_meta["embedding_model"])

boot()

def _retrieve(query: str, k: int) -> Tuple[List[Dict], List[float]]:
    q_vec = _embed_model.encode([query], convert_to_numpy=True, normalize_embeddings=True).astype("float32")
    D, I = _index.search(q_vec, k)
    scores = D[0].tolist()
    hits = []
    for pos, idx in enumerate(I[0].tolist()):
        if 0 <= idx < len(_chunks):
            c = _chunks[idx]
            hits.append({
                "id": c["id"],
                "source": c["source"],
                "local_chunk_id": c["local_chunk_id"],
                "n_words": c["n_words"],
                "text": c["text"],
                "score": float(scores[pos]),
            })
    return hits, scores

def _format_context(hits: List[Dict]) -> str:
    parts = []
    for h in hits:
        header = f"[{h['source']}#chunk{h['local_chunk_id']} | score={h['score']:.3f}]"
        parts.append(f"{header}\n{h['text']}")
    return "\n\n---\n\n".join(parts)

class ChatRequest(BaseModel):
    question: str
    top_k: Optional[int] = None
    threshold: Optional[float] = None
    strict: Optional[bool] = False  

class ChatResponse(BaseModel):
    answer: str
    sources: List[Dict]

@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    top_k = req.top_k or config.TOP_K
    threshold = req.threshold or config.SIM_THRESHOLD
    hits, _ = _retrieve(req.question, top_k)

    if not hits or hits[0]["score"] < threshold:
        return ChatResponse(answer="I do not know.", sources=hits)

    ctx = _format_context(hits)
    gen = Generator()  
    ans = gen.generate(context=ctx, question=req.question, strict=req.strict or False)
    return ChatResponse(answer=ans, sources=hits)

@app.get("/chat/stream")
def chat_stream(question: str, top_k: int = config.TOP_K, threshold: float = config.SIM_THRESHOLD, strict: bool = False):
    hits, _ = _retrieve(question, top_k)
    if not hits or hits[0]["score"] < threshold:
        def gen():
            yield "data: " + json.dumps({"delta": "", "done": True, "answer": "I do not know.", "sources": hits}) + "\n\n"
        return StreamingResponse(gen(), media_type="text/event-stream")

    ctx = _format_context(hits)
    genr = Generator()
    full = genr.generate(context=ctx, question=question, strict=strict)

    def streamer():
        for i in range(0, len(full), 40):
            yield "data: " + json.dumps({"delta": full[i:i+40]}) + "\n\n"
        yield "data: " + json.dumps({"done": True, "answer": full, "sources": hits}) + "\n\n"

    return StreamingResponse(streamer(), media_type="text/event-stream")
