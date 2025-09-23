import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TRANSCRIPTS_DIR = os.path.join(BASE_DIR, "transcriptions_videos")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
INDEX_DIR = os.path.join(BASE_DIR, "data", "index")

os.makedirs(PROCESSED_DIR, exist_ok=True)
os.makedirs(INDEX_DIR, exist_ok=True)

CHUNKS_JSONL = os.path.join(PROCESSED_DIR, "chunks.jsonl")   
META_JSON     = os.path.join(INDEX_DIR, "meta.json")         
FAISS_INDEX   = os.path.join(INDEX_DIR, "index.faiss")       

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

CHUNK_SIZE = 200          
CHUNK_OVERLAP = 30       

TOP_K = 5
SIM_THRESHOLD = 0.05      

GEN_MODEL = "google/flan-t5-base"
MAX_INPUT_TOKENS = 512
MAX_OUTPUT_TOKENS = 200

SEED = 42
