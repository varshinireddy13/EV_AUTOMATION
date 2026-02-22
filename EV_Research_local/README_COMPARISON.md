# EV Research LLM Comparison System

## Overview
This system compares responses from different LLMs (Gemini with/without RAG, TinyLlama with RAG) for EV supply chain research questions.

## Files Structure

### Core System Files
- `config.py` - Configuration settings for LLMs and parameters
- `data_loader.py` - Loads Excel data into vector store for RAG
- `gemini_llm.py` - Gemini LLM integration with RAG support
- `llm_comparator.py` - Main automation system for comparing LLM responses
- `rag_pipeline.py` - RAG pipeline for TinyLlama
- `vector_store.py` - Vector store operations using Qdrant
- `run_comparison.py` - Script to run the complete comparison

### Data Files
- `GNEM updated excel.xlsx` - Source data for RAG (EV supply chain database)
- `sample_questions.xlsx` - Input questions for LLM comparison
- `llm_comparison_report.xlsx` - Generated comparison report

### Configuration
- `.env` - Environment variables (contains Gemini API key)
- `requirements.txt` - Python dependencies
- `pyproject.toml` - Project configuration

## Usage

### Setup
1. Install dependencies: `pip install -r requirements.txt`
2. Set up `.env` file with your Gemini API key
3. Ensure Ollama is running with TinyLlama model

### Run Comparison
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
