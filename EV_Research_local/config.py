"""
Configuration file for LLM comparison automation system
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Ollama/TinyLlama Configuration
OLLAMA_MODEL = "tinyllama"
OLLAMA_HOST = "localhost"
OLLAMA_PORT = 11434

# Gemini Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-1.5-flash"

# Vector Store Configuration
QDRANT_HOST = "localhost"
QDRANT_PORT = 6333
QDRANT_USE_MEMORY = True
COLLECTION_NAME = "ev_research"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
EMBEDDING_DIMENSION = 384
TOP_K_RESULTS = 5

# LLM Generation Parameters
TEMPERATURE = 0.7
MAX_TOKENS = 1000

# Excel Configuration
INPUT_EXCEL_FILE = "questions.xlsx"
OUTPUT_EXCEL_FILE = "llm_comparison_report.xlsx"
QUESTION_COLUMN = "Question"
BATCH_SIZE = 10

# Logging
LOG_LEVEL = "INFO"
