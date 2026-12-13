from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
CHROMA_DIR = DATA_DIR / "chroma_db"
DB_PATH = DATA_DIR / "employees.db"
ZIP_PATH = DATA_DIR / "TechNova_HR_RAG_Dataset_v2.zip"

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
# LLM_MODEL = "llama-3.3-70b-versatile"
LLM_MODEL = 'openai/gpt-oss-120b'
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
COLLECTION_NAME = "technova_hr"