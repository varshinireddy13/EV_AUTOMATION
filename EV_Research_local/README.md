# RAG Pipeline with Streamlit, Ollama, and Qdrant

A complete Retrieval-Augmented Generation (RAG) system with a user-friendly Streamlit interface for document Q&A.

## Features

- Document Upload: Support for PDF, DOCX, and TXT files
- Vector Search: Powered by Qdrant for efficient similarity search
- AI Responses: Uses Ollama for natural language generation
- Interactive Chat: Ask questions and get context-aware answers
- Document Management: Track uploaded files and database statistics

## Prerequisites

1. **Python 3.8+**
2. **uv** - Fast Python package installer
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```
3. **Ollama** - Local LLM runtime
   ```bash
   # Install from https://ollama.ai or use:
   curl -fsSL https://ollama.com/install.sh | sh
   ```

## Installation

Follow these commands one by one:

### 1. Create virtual environment
```bash
uv venv
```

### 2. Activate virtual environment
```bash
source .venv/bin/activate
```

### 3. Install dependencies
```bash
uv sync
```

### 4. Start Ollama server
Open a new terminal and run:
```bash
ollama serve
```

### 5. Pull your preferred model
In another terminal:
```bash
ollama pull [MODELNAME]
# Or use another model like:
# ollama pull llama2
# ollama pull mistral
```

### 6. Configure the model
Edit `config.py` and set your model:
```python
OLLAMA_MODEL = "[MODELNAME]"  # Change to your pulled model
```

### 7. Run the application
```bash
streamlit run streamlit_ui.py
```

The app will open in your browser at `http://localhost:8501`

## Usage

### Step 1: Upload Documents
1. Navigate to the "Upload Documents" tab
2. Click "Choose files to upload"
3. Select PDF, DOCX, or TXT files
4. Click "Process and Upload"
5. Wait for processing to complete

### Step 2: Ask Questions
1. Navigate to the "Ask Questions" tab
```bash
python run_comparison.py
```

This will:
1. Load GNEM data into vector store
2. Process all questions through 3 LLM configurations
3. Generate `llm_comparison_report.xlsx` with 4 columns:
   - Question
   - Response with RAG using Gemini
   - Response without RAG using Gemini
   - Response with local LLM with RAG

## Output Format
The comparison report contains exactly 4 columns as requested for easy comparison between different LLM responses.
The app uses in-memory Qdrant by default. For persistent storage:
```python
# In config.py
QDRANT_USE_MEMORY = False
```

## License

MIT License
