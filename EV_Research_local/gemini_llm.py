"""
Gemini LLM integration for question answering with and without RAG
"""

from typing import Dict, Optional
import google.generativeai as genai
import config
from vector_store import VectorStore


class GeminiLLM:
    """Handles Gemini LLM interactions with and without RAG"""
    
    def __init__(self, vector_store: Optional[VectorStore] = None):
        """Initialize Gemini LLM
        
        Args:
            vector_store: Optional vector store for RAG functionality
        """
        if not config.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        genai.configure(api_key=config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(config.GEMINI_MODEL)
        self.vector_store = vector_store
        self.use_rag = vector_store is not None
    
    def retrieve_context(self, query: str, top_k: int = config.TOP_K_RESULTS) -> str:
        """Retrieve relevant context from vector store"""
        if not self.vector_store:
            return ""
        
        results = self.vector_store.search(query, top_k=top_k)
        
        if not results:
            return "No relevant context found."
        
        context_parts = []
        for i, result in enumerate(results, 1):
            source = result['metadata'].get('filename', 'Unknown')
            text = result['text']
            context_parts.append(f"[Source {i}: {source}]\n{text}")
        
        return "\n\n".join(context_parts)
    
    def generate_prompt(self, query: str, context: str = "") -> str:
        """Generate prompt for Gemini"""
        if self.use_rag and context:
            prompt = f"""You are a helpful assistant that answers questions based on the provided context.

Context:
{context}

Question: {query}

Instructions:
- Answer the question based on the context provided above
- If the context doesn't contain enough information to answer the question, say so
- Be concise and accurate
- Cite the source when relevant

Answer:"""
        else:
            prompt = f"""You are a helpful assistant that answers questions accurately.

Question: {query}

Instructions:
- Provide a direct and accurate answer
- Be concise but thorough
- If you don't know the answer, say so

Answer:"""
        
        return prompt
    
    def query(self, question: str) -> Dict:
        """Process a question through Gemini"""
        try:
            # Retrieve context if using RAG
            context = ""
            if self.use_rag:
                context = self.retrieve_context(question)
            
            # Generate prompt
            prompt = self.generate_prompt(question, context)
            
            # Get response from Gemini
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=config.TEMPERATURE,
                    max_output_tokens=config.MAX_TOKENS,
                )
            )
            
            answer = response.text
            
            return {
                'answer': answer,
                'context': context if self.use_rag else None,
                'success': True,
                'model': config.GEMINI_MODEL,
                'rag_enabled': self.use_rag
            }
            
        except Exception as e:
            return {
                'answer': f"Error generating response: {str(e)}",
                'context': context if self.use_rag else None,
                'success': False,
                'error': str(e),
                'model': config.GEMINI_MODEL,
                'rag_enabled': self.use_rag
            }
    
    def query_without_rag(self, question: str) -> Dict:
        """Query Gemini without RAG"""
        # Temporarily disable RAG
        original_rag_state = self.use_rag
        self.use_rag = False
        
        try:
            result = self.query(question)
            result['rag_enabled'] = False
            return result
        finally:
            # Restore original RAG state
            self.use_rag = original_rag_state
    
    def query_with_rag(self, question: str) -> Dict:
        """Query Gemini with RAG"""
        if not self.vector_store:
            raise ValueError("Vector store not available for RAG")
        
        # Ensure RAG is enabled
        original_rag_state = self.use_rag
        self.use_rag = True
        
        try:
            result = self.query(question)
            result['rag_enabled'] = True
            return result
        finally:
            # Restore original RAG state
            self.use_rag = original_rag_state
