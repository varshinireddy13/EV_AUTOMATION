"""
Simple script to run the LLM comparison system
"""

from llm_comparator import LLMComparator
from data_loader import ExcelDataLoader
from vector_store import VectorStore
import logging

def main():
    """Main function to run the comparison"""
    print("Starting LLM Comparison System...")
    print("=" * 50)
    
    try:
        # Initialize vector store and load GNEM data first
        print("Loading GNEM Excel data into vector store...")
        vector_store = VectorStore()
        data_loader = ExcelDataLoader(vector_store)
        
        # Load the GNEM Excel file
        ingestion_result = data_loader.ingest_excel_to_vector_store(
            "GNEM updated excel.xlsx", 
            clear_existing=True
        )
        
        print(f"✓ Successfully loaded {ingestion_result['chunks_added']} data chunks")
        print(f"✓ Vector store now contains {ingestion_result['collection_info'].get('points_count', 'unknown')} points")
        print()
        
        # Initialize the comparator (will use the loaded data)
        print("Initializing LLM comparator...")
        comparator = LLMComparator()
        
        # Run comparison with sample questions
        print("Running comparison with sample questions...")
        report = comparator.run_comparison(
            input_excel="sample_questions_fixed.xlsx",
            output_excel="llm_comparison_report.xlsx"
        )
        
        print("\nComparison completed successfully!")
        print(f"Report saved to: llm_comparison_report.xlsx")
        print(f"Total questions processed: {len(report)}")
        
        print(f"\nReport format:")
        print(f"- Column 1: Question")
        print(f"- Column 2: Response with RAG using Gemini")
        print(f"- Column 3: Response without RAG using Gemini") 
        print(f"- Column 4: Response with local LLM with RAG")
        
    except Exception as e:
        print(f"Error during comparison: {str(e)}")
        logging.error(f"Comparison failed: {str(e)}")

if __name__ == "__main__":
    main()
