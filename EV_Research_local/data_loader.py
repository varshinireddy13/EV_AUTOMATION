"""
Data loader for ingesting Excel data into vector store for RAG
"""

import pandas as pd
import logging
from typing import List, Dict
import config
from vector_store import VectorStore


class ExcelDataLoader:
    """Loads Excel data into vector store for RAG functionality"""
    
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
        self.setup_logging()
    
    def setup_logging(self):
        """Setup logging"""
        logging.basicConfig(level=logging.INFO)
    
    def load_excel_data(self, file_path: str, sheet_name: str = None) -> pd.DataFrame:
        """Load data from Excel file"""
        try:
            if sheet_name:
                df = pd.read_excel(file_path, sheet_name=sheet_name, engine='openpyxl')
            else:
                # Read first sheet
                df = pd.read_excel(file_path, engine='openpyxl')
            
            logging.info(f"Loaded Excel data: {df.shape[0]} rows, {df.shape[1]} columns")
            return df
            
        except Exception as e:
            logging.error(f"Error loading Excel file {file_path}: {str(e)}")
            raise
    
    def dataframe_to_chunks(self, df: pd.DataFrame, chunk_size: int = 5) -> List[Dict]:
        """Convert DataFrame rows to text chunks for vector store"""
        chunks = []
        
        for i in range(0, len(df), chunk_size):
            chunk_df = df.iloc[i:i + chunk_size]
            
            # Convert chunk to text representation
            chunk_text = self._dataframe_to_text(chunk_df, start_row=i+1)
            
            # Create chunk with metadata
            chunk = {
                'text': chunk_text,
                'metadata': {
                    'filename': 'GNEM updated excel.xlsx',
                    'sheet': 'Main Data',
                    'rows': f"{i+1}-{min(i+chunk_size, len(df))}",
                    'total_rows': len(df),
                    'columns': list(df.columns)
                }
            }
            chunks.append(chunk)
        
        logging.info(f"Created {len(chunks)} chunks from {len(df)} rows")
        return chunks
    
    def _dataframe_to_text(self, chunk_df: pd.DataFrame, start_row: int) -> str:
        """Convert DataFrame chunk to readable text"""
        text_parts = []
        text_parts.append(f"Data rows {start_row} to {start_row + len(chunk_df) - 1}:")
        text_parts.append("")
        
        # Add column headers
        headers = " | ".join(str(col) for col in chunk_df.columns)
        text_parts.append(f"Columns: {headers}")
        text_parts.append("")
        
        # Add each row
        for idx, row in chunk_df.iterrows():
            row_text = []
            for col in chunk_df.columns:
                value = row[col]
                if pd.isna(value):
                    value = "N/A"
                row_text.append(f"{col}: {value}")
            
            text_parts.append(" | ".join(row_text))
        
        return "\n".join(text_parts)
    
    def load_all_sheets(self, file_path: str) -> List[Dict]:
        """Load all sheets from Excel file"""
        all_chunks = []
        
        try:
            # Get all sheet names
            excel_file = pd.ExcelFile(file_path, engine='openpyxl')
            sheet_names = excel_file.sheet_names
            
            logging.info(f"Found {len(sheet_names)} sheets: {sheet_names}")
            
            for sheet_name in sheet_names:
                logging.info(f"Processing sheet: {sheet_name}")
                
                # Load sheet data
                df = pd.read_excel(file_path, sheet_name=sheet_name, engine='openpyxl')
                
                if df.empty:
                    logging.warning(f"Sheet '{sheet_name}' is empty, skipping...")
                    continue
                
                # Convert to chunks
                chunks = self.dataframe_to_chunks(df)
                
                # Update metadata with sheet name
                for chunk in chunks:
                    chunk['metadata']['sheet'] = sheet_name
                
                all_chunks.extend(chunks)
                
                logging.info(f"Added {len(chunks)} chunks from sheet '{sheet_name}'")
            
            logging.info(f"Total chunks created: {len(all_chunks)}")
            return all_chunks
            
        except Exception as e:
            logging.error(f"Error loading Excel sheets: {str(e)}")
            raise
    
    def ingest_excel_to_vector_store(self, file_path: str, clear_existing: bool = True):
        """Load Excel data and ingest into vector store"""
        try:
            logging.info(f"Starting ingestion of {file_path}")
            
            # Clear existing data if requested
            if clear_existing:
                logging.info("Clearing existing vector store data...")
                self.vector_store.delete_collection()
            
            # Load all sheets
            chunks = self.load_all_sheets(file_path)
            
            if not chunks:
                raise ValueError("No data chunks created from Excel file")
            
            # Add to vector store
            logging.info("Adding chunks to vector store...")
            added_count = self.vector_store.add_documents(chunks)
            
            # Get collection info
            collection_info = self.vector_store.get_collection_info()
            
            logging.info(f"Successfully ingested {added_count} chunks into vector store")
            logging.info(f"Collection info: {collection_info}")
            
            return {
                'chunks_added': added_count,
                'collection_info': collection_info,
                'file_path': file_path
            }
            
        except Exception as e:
            logging.error(f"Error during ingestion: {str(e)}")
            raise


def main():
    """Test the data loader"""
    vector_store = VectorStore()
    loader = ExcelDataLoader(vector_store)
    
    # Load the GNEM Excel file
    result = loader.ingest_excel_to_vector_store("GNEM updated excel.xlsx")
    
    print("Ingestion completed!")
    print(f"Chunks added: {result['chunks_added']}")
    print(f"Collection info: {result['collection_info']}")


if __name__ == "__main__":
    main()
