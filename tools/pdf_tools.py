import os
import time
from typing import List, Dict, Any
from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

def extract_and_chunk_pdf(
    file_path: str,
    company: str,
    document_type: str,
    reporting_year: str
) -> List[Document]:
    """
    Parses a PDF file, extracts page-by-page text, chunks it, and returns
    a list of Document objects with appropriate metadata.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"PDF file not found at: {file_path}")
        
    reader = PdfReader(file_path)
    documents = []
    filename = os.path.basename(file_path)
    upload_timestamp = float(time.time())
    
    # Process page-by-page to keep page numbers in metadata
    for page_idx, page in enumerate(reader.pages):
        page_text = page.extract_text()
        if not page_text:
            continue
            
        # Clean basic whitespace
        page_text = " ".join(page_text.split())
        
        # Create a document for this page
        doc = Document(
            page_content=page_text,
            metadata={
                "filename": filename,
                "company": company,
                "document_type": document_type,
                "reporting_year": reporting_year,
                "page": page_idx + 1,
                "upload_timestamp": upload_timestamp
            }
        )
        documents.append(doc)
        
    # Split text into chunks using RecursiveCharacterTextSplitter
    # Standard chunk sizes for financial reports (approx 1000 chars, 200 overlap)
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len
    )
    
    chunked_docs = text_splitter.split_documents(documents)
    return chunked_docs
