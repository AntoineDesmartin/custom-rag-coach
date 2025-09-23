import os
import re
import json
from typing import List, Dict, Iterable, Tuple

import numpy as np
import faiss
from tqdm import tqdm
from sentence_transformers import SentenceTransformer

from . import config


def list_txt_files(folder: str) -> List[str]:
    files = []
    for name in os.listdir(folder):
        if name.lower().endswith(".txt"):
            files.append(os.path.join(folder, name))
    files.sort()
    return files


TIMESTAMP_PATTERNS = [
    # 00:00:05.123 or 00:05.123 at start of line
    r"^\s*\d{1,2}:\d{2}:\d{2}\.\d{1,3}\s*",
    r"^\s*\d{1,2}:\d{2}\.\d{1,3}\s*",
    # 00:00:05 or 0:05 or 00:05 at start of line
    r"^\s*\d{1,2}:\d{2}:\d{2}\s*",
    r"^\s*\d{1,2}:\d{2}\s*",
]

NOISE_PATTERNS = [
    r"^\s*#.*$",           
    r"^\s*\[.*?\]\s*$",     
    r"^\s*http[s]?://\S+$", 
]


def clean_line(line: str) -> str:
    line = line.strip()
    if not line:
        return ""
    for pat in NOISE_PATTERNS:
        if re.match(pat, line, flags=re.IGNORECASE):
            return ""
    for pat in TIMESTAMP_PATTERNS:
        line = re.sub(pat, "", line)
    line = re.sub(r"\s+", " ", line)
    return line.strip()


def load_and_clean_text(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        raw = f.read()
    lines = raw.splitlines()
    cleaned = [clean_line(ln) for ln in lines]
    cleaned = [ln for ln in cleaned if ln] 
    text = " ".join(cleaned)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def chunk_words(text: str, size: int, overlap: int) -> List[str]:
    if not text:
        return []
    words = text.split()
    if len(words) <= size:
        return [" ".join(words)]
    chunks = []
    step = max(1, size - overlap)
    for i in range(0, len(words), step):
        part = words[i : i + size]
        if not part:
            break
        chunks.append(" ".join(part))
        if i + size >= len(words):
            break
    return chunks


def build_embeddings(chunks: List[str], model_name: str) -> np.ndarray:
    model = SentenceTransformer(model_name)
    vecs = model.encode(
        chunks,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True,
    )
    return vecs.astype("float32")


def save_chunks_jsonl(chunks_meta: List[Dict], out_path: str) -> None:
    with open(out_path, "w", encoding="utf-8") as f:
        for obj in chunks_meta:
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def save_meta_json(meta: Dict, out_path: str) -> None:
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)


def build_faiss_index(embeddings: np.ndarray, out_path: str) -> faiss.Index:
    d = embeddings.shape[1]
    index = faiss.IndexFlatIP(d)  
    index.add(embeddings)
    faiss.write_index(index, out_path)
    return index


def ingest() -> Tuple[int, int]:
    txt_paths = list_txt_files(config.TRANSCRIPTS_DIR)
    if not txt_paths:
        raise FileNotFoundError(
            f"No .txt transcripts found in {config.TRANSCRIPTS_DIR}. "
            "Drop files like video1.txt into that folder."
        )

    all_chunks: List[str] = []
    chunks_meta: List[Dict] = []
    chunk_global_id = 0

    print(f"Found {len(txt_paths)} transcript files.")
    for p in tqdm(txt_paths, desc="Cleaning & chunking"):
        source_name = os.path.basename(p)
        text = load_and_clean_text(p)
        chunks = chunk_words(
            text,
            size=config.CHUNK_SIZE,
            overlap=config.CHUNK_OVERLAP,
        )
        for local_id, ch in enumerate(chunks):
            meta = {
                "id": chunk_global_id,            
                "source": source_name,            
                "local_chunk_id": local_id,       
                "n_words": len(ch.split()),
                "text": ch,
            }
            chunks_meta.append(meta)
            all_chunks.append(ch)
            chunk_global_id += 1

    save_chunks_jsonl(chunks_meta, config.CHUNKS_JSONL)

    print(f"Embedding {len(all_chunks)} chunks with {config.EMBEDDING_MODEL}…")
    emb = build_embeddings(all_chunks, config.EMBEDDING_MODEL)

    print("Building FAISS index…")
    index = build_faiss_index(emb, config.FAISS_INDEX)

    meta = {
        "embedding_model": config.EMBEDDING_MODEL,
        "dimension": int(emb.shape[1]),
        "num_chunks": int(emb.shape[0]),
        "faiss_index": os.path.basename(config.FAISS_INDEX),
        "chunks_jsonl": os.path.basename(config.CHUNKS_JSONL),
        "chunk_size": config.CHUNK_SIZE,
        "chunk_overlap": config.CHUNK_OVERLAP,
    }
    save_meta_json(meta, config.META_JSON)

    print(f"Done. Index at: {config.FAISS_INDEX}")
    print(f"Chunks mapping at: {config.CHUNKS_JSONL}")
    return len(txt_paths), len(all_chunks)


if __name__ == "__main__":
    n_files, n_chunks = ingest()
    print(f"Ingested {n_files} files into {n_chunks} chunks.")
