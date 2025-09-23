import os
import json
import argparse
from typing import List, Dict, Tuple

import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

from . import config
from .llm import Generator


def _load_chunks_jsonl(path: str) -> List[Dict]:
    items = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                items.append(json.loads(line))
    return items


def _load_index_and_meta():
    if not os.path.exists(config.FAISS_INDEX):
        raise FileNotFoundError(f"FAISS index not found at {config.FAISS_INDEX}. Run: python -m src.ingest")
    if not os.path.exists(config.CHUNKS_JSONL):
        raise FileNotFoundError(f"Chunks mapping missing at {config.CHUNKS_JSONL}. Run: python -m src.ingest")

    index = faiss.read_index(config.FAISS_INDEX)
    meta = json.load(open(config.META_JSON, "r", encoding="utf-8"))
    chunks = _load_chunks_jsonl(config.CHUNKS_JSONL)
    return index, meta, chunks


def _retrieve(query: str, index, embed_model, chunks: List[Dict], k: int) -> Tuple[List[Dict], List[float]]:
    q_vec = embed_model.encode([query], convert_to_numpy=True, normalize_embeddings=True).astype("float32")
    D, I = index.search(q_vec, k)
    scores = D[0].tolist()
    hits = []
    for pos, idx in enumerate(I[0].tolist()):
        if idx < 0 or idx >= len(chunks):
            continue
        item = chunks[idx]
        item_out = {
            "id": item["id"],
            "source": item["source"],
            "local_chunk_id": item["local_chunk_id"],
            "n_words": item["n_words"],
            "text": item["text"],
            "score": float(scores[pos]),
        }
        hits.append(item_out)
    return hits, scores


def _format_context(hits: List[Dict]) -> str:
    parts = []
    for h in hits:
        header = f"[{h['source']}#chunk{h['local_chunk_id']} | score={h['score']:.3f}]"
        parts.append(f"{header}\n{h['text']}")
    return "\n\n---\n\n".join(parts)


def ask(question: str, top_k: int = None, sim_threshold: float = None):
    top_k = top_k or config.TOP_K
    sim_threshold = sim_threshold or config.SIM_THRESHOLD

    index, meta, chunks = _load_index_and_meta()
    embed_model = SentenceTransformer(meta["embedding_model"])

    hits, scores = _retrieve(question, index, embed_model, chunks, k=top_k)

    if not hits or float(hits[0]["score"]) < sim_threshold:
        print("Answer: I do not know.")
        print(f"(No relevant context found: top_score={hits[0]['score'] if hits else 'N/A':>})")
        return

    context = _format_context(hits)
    gen = Generator()
    answer = gen.generate(context=context, question=question)

    print("\nQ:", question)
    print("\nAnswer:", answer, "\n")
    print("Sources:")
    for h in hits:
        print(f" - {h['source']} (chunk {h['local_chunk_id']}, score {h['score']:.3f})")


def main():
    parser = argparse.ArgumentParser(description="Custom RAG Coach — CLI")
    parser.add_argument("question", nargs="*", help="Your question")
    parser.add_argument("--top-k", type=int, default=None, help="Number of chunks to retrieve (default from config)")
    parser.add_argument("--threshold", type=float, default=None, help="Min cosine similarity to accept (default from config)")
    args = parser.parse_args()

    if not args.question:
        print("Usage: python -m src.rag_cli \"Your question here\"")
        return

    question = " ".join(args.question).strip()
    ask(question, top_k=args.top_k, sim_threshold=args.threshold)


if __name__ == "__main__":
    main()
