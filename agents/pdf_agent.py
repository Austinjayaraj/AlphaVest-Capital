from config.settings import get_llm
from config.prompts import PDF_AGENT_SYSTEM_PROMPT
from memory.vector_memory import VectorMemoryManager
from models.schemas import Source
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from typing import List, Dict, Any

class PDFQAAnswer(BaseModel):
    answer: str = Field(description="Direct, complete response to the user query based ONLY on the context provided.")
    sources: List[Source] = Field(default_factory=list, description="Explicit source files, page numbers, and snippets used.")
    information_found: Any = Field(description="Set to true if context contained enough details, false otherwise.")

def run_pdf_agent(query: str, company: str = None) -> PDFQAAnswer:
    """
    Answers a question about uploaded financial documents.
    Queries ChromaDB for context chunks, filters by company if specified,
    and returns a structured response with page/file citations.
    """
    vmm = VectorMemoryManager()
    
    # 1. Fetch relevant chunks from ChromaDB
    filters = {}
    if company:
        filters["company"] = company
        
    chunks = vmm.query_documents(query=query, n_results=6, filters=filters if filters else None)
    
    if not chunks:
        return PDFQAAnswer(
            answer="The uploaded document does not provide enough information to answer this question. No relevant context was found in the database.",
            sources=[],
            information_found=False
        )
        
    # 2. Assemble context text for LLM
    context_text = ""
    for idx, chunk in enumerate(chunks):
        meta = chunk.get("metadata", {})
        fname = meta.get("filename", "document.pdf")
        page = meta.get("page", "unknown")
        context_text += f"Chunk [{idx+1}]: Document: {fname}, Page: {page}\nContent: {chunk.get('content')}\n\n"
        
    # 3. Call LLM for answering
    try:
        model = get_llm()
        structured_model = model.with_structured_output(PDFQAAnswer)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", PDF_AGENT_SYSTEM_PROMPT),
            ("user", "Question: {query}\n\nRetrieved Context:\n{context}")
        ])
        
        chain = prompt | structured_model
        qa_result = chain.invoke({"query": query, "context": context_text})
        
        # Coerce information_found to a boolean
        if isinstance(qa_result.information_found, str):
            qa_result.information_found = qa_result.information_found.lower() in ("true", "1", "yes")
        else:
            qa_result.information_found = bool(qa_result.information_found)
            
        # Double check citations. Sometimes LLM misses compiling sources field, so we map them if empty
        if not qa_result.sources and qa_result.information_found:
            mapped_sources = []
            seen = set()
            for chunk in chunks:
                meta = chunk.get("metadata", {})
                fname = meta.get("filename", "document.pdf")
                page = str(meta.get("page", "unknown"))
                key = f"{fname}_{page}"
                if key not in seen:
                    seen.add(key)
                    mapped_sources.append(Source(
                        title=f"Page {page}",
                        source_name=fname,
                        page=page
                    ))
            qa_result.sources = mapped_sources[:4]
            
        return qa_result
        
    except Exception as e:
        # Graceful fallback
        return PDFQAAnswer(
            answer=f"Error analyzing documents: {str(e)}",
            sources=[],
            information_found=False
        )
