"""
LLM Comparison Automation System
Compares responses from Gemini (with/without RAG) and TinyLlama (with RAG)
"""

import pandas as pd
import time
import logging
from typing import List, Dict
from datetime import datetime
import config
from vector_store import VectorStore
from rag_pipeline import RAGPipeline
from gemini_llm import GeminiLLM


class LLMComparator:
    """Automated LLM comparison system"""
    
    def __init__(self):
        """Initialize the comparator with all LLMs"""
        self.setup_logging()
        
        # Initialize vector store
        self.vector_store = VectorStore()
        
        # Initialize TinyLlama with RAG
        self.tinyllama_rag = RAGPipeline(self.vector_store)
        
        # Initialize Gemini instances
        self.gemini_with_rag = GeminiLLM(vector_store=self.vector_store)
        self.gemini_without_rag = GeminiLLM(vector_store=None)
        
        logging.info("LLM Comparator initialized successfully")
    
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=getattr(logging, config.LOG_LEVEL),
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('llm_comparison.log'),
                logging.StreamHandler()
            ]
        )
    
    def read_questions_from_excel(self, file_path: str) -> List[str]:
        """Read questions from Excel file"""
        try:
            df = pd.read_excel(file_path, engine='openpyxl')
            
            if config.QUESTION_COLUMN not in df.columns:
                raise ValueError(f"Column '{config.QUESTION_COLUMN}' not found in Excel file")
            
            questions = df[config.QUESTION_COLUMN].dropna().tolist()
            logging.info(f"Loaded {len(questions)} questions from {file_path}")
            
            return questions
            
        except Exception as e:
            logging.error(f"Error reading questions from Excel: {str(e)}")
            raise
    
    def process_single_question(self, question: str, question_num: int) -> Dict:
        """Process a single question through all LLMs"""
        logging.info(f"Processing question {question_num}: {question[:50]}...")
        
        results = {
            'question_number': question_num,
            'question': question,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # Process with Gemini without RAG
        try:
            logging.info("Querying Gemini without RAG...")
            gemini_no_rag_result = self.gemini_without_rag.query_without_rag(question)
            results['gemini_without_rag'] = gemini_no_rag_result['answer']
            results['gemini_without_rag_success'] = gemini_no_rag_result['success']
            time.sleep(1)  # Rate limiting
        except Exception as e:
            logging.error(f"Gemini without RAG error: {str(e)}")
            results['gemini_without_rag'] = f"Error: {str(e)}"
            results['gemini_without_rag_success'] = False
        
        # Process with Gemini with RAG
        try:
            logging.info("Querying Gemini with RAG...")
            gemini_rag_result = self.gemini_with_rag.query_with_rag(question)
            results['gemini_with_rag'] = gemini_rag_result['answer']
            results['gemini_with_rag_success'] = gemini_rag_result['success']
            results['gemini_rag_context'] = str(gemini_rag_result.get('context', ''))[:200]  # Truncate context
            time.sleep(1)  # Rate limiting
        except Exception as e:
            logging.error(f"Gemini with RAG error: {str(e)}")
            results['gemini_with_rag'] = f"Error: {str(e)}"
            results['gemini_with_rag_success'] = False
        
        # Process with TinyLlama with RAG
        try:
            logging.info("Querying TinyLlama with RAG...")
            tinyllama_result = self.tinyllama_rag.query(question)
            results['tinyllama_with_rag'] = tinyllama_result['answer']
            results['tinyllama_with_rag_success'] = tinyllama_result['success']
            results['tinyllama_rag_context'] = str(tinyllama_result.get('context', ''))[:200]  # Truncate context
            time.sleep(1)  # Rate limiting
        except Exception as e:
            logging.error(f"TinyLlama with RAG error: {str(e)}")
            results['tinyllama_with_rag'] = f"Error: {str(e)}"
            results['tinyllama_with_rag_success'] = False
        
        logging.info(f"Completed question {question_num}")
        return results
    
    def process_questions_batch(self, questions: List[str], start_idx: int = 0) -> List[Dict]:
        """Process questions in batches"""
        all_results = []
        
        for i, question in enumerate(questions, start=start_idx + 1):
            try:
                result = self.process_single_question(question, i)
                all_results.append(result)
                
                # Progress logging
                if i % config.BATCH_SIZE == 0:
                    logging.info(f"Processed {i}/{len(questions) + start_idx} questions")
                
            except Exception as e:
                logging.error(f"Error processing question {i}: {str(e)}")
                # Add error result
                error_result = {
                    'question_number': i,
                    'question': question,
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'error': str(e)
                }
                all_results.append(error_result)
        
        return all_results
    
    def generate_comparison_report(self, results: List[Dict]) -> pd.DataFrame:
        """Generate comparison report DataFrame with 4 columns as requested"""
        report_data = []
        
        for result in results:
            row = {
                'Question': result['question'],
                'Response with RAG using Gemini': result.get('gemini_with_rag', ''),
                'Response without RAG using Gemini': result.get('gemini_without_rag', ''),
                'Response with local LLM with RAG': result.get('tinyllama_with_rag', '')
            }
            
            report_data.append(row)
        
        df = pd.DataFrame(report_data)
        return df
    
    def save_report_to_excel(self, df: pd.DataFrame, output_file: str):
        """Save comparison report to Excel file"""
        try:
            # Save to single sheet as requested
            df.to_excel(output_file, engine='openpyxl', index=False)
            
            logging.info(f"Comparison report saved to {output_file}")
            
        except Exception as e:
            logging.error(f"Error saving Excel report: {str(e)}")
            raise
    
    def run_comparison(self, input_excel: str = None, output_excel: str = None):
        """Run the complete comparison process"""
        input_file = input_excel or config.INPUT_EXCEL_FILE
        output_file = output_excel or config.OUTPUT_EXCEL_FILE
        
        logging.info(f"Starting LLM comparison from {input_file}")
        
        try:
            # Read questions
            questions = self.read_questions_from_excel(input_file)
            
            if not questions:
                raise ValueError("No questions found in the Excel file")
            
            logging.info(f"Processing {len(questions)} questions...")
            
            # Process all questions
            results = self.process_questions_batch(questions)
            
            # Generate report
            report_df = self.generate_comparison_report(results)
            
            # Save report
            self.save_report_to_excel(report_df, output_file)
            
            logging.info(f"Comparison completed successfully! Report saved to {output_file}")
            
            return report_df
            
        except Exception as e:
            logging.error(f"Comparison process failed: {str(e)}")
            raise


if __name__ == "__main__":
    # Example usage
    comparator = LLMComparator()
    comparator.run_comparison()
