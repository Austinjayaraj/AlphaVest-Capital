import os
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any
from langchain_core.documents import Document
from config.settings import CHROMA_DIR, get_setting

class VectorMemoryManager:
    """
    Manages Vector Embeddings and ChromaDB RAG.
    Creates and separates:
    1. alphavest_documents (PDF RAG Knowledge Base)
    2. alphavest_memory (User preferences and interaction history context)
    """
    def __init__(self):
        # Initialize persistent Chroma client
        self.client = chromadb.PersistentClient(path=str(CHROMA_DIR))
        
        # Decide embedding function based on available LLM provider keys
        self.embedding_function = self._get_embedding_function()
        
        # Initialize collections
        self.doc_collection = self.client.get_or_create_collection(
            name="alphavest_documents",
            embedding_function=self.embedding_function
        )
        self.mem_collection = self.client.get_or_create_collection(
            name="alphavest_memory",
            embedding_function=self.embedding_function
        )

    def _get_embedding_function(self):
        """
        Returns a ChromaDB-compatible embedding function.
        Defaults to OpenAI or Gemini, or falls back to standard Chroma DB default.
        """
        from chromadb.api.types import Documents, Embeddings, EmbeddingFunction

        openai_key = get_setting("OPENAI_API_KEY")
        google_key = get_setting("GOOGLE_API_KEY")

        if openai_key:
            class LangChainOpenAIEmbeddingFunction(EmbeddingFunction):
                def __init__(self, api_key: str):
                    from langchain_openai import OpenAIEmbeddings
                    self.embedder = OpenAIEmbeddings(
                        api_key=api_key,
                        model="text-embedding-3-small"
                    )
                def __call__(self, input: Documents) -> Embeddings:
                    return self.embedder.embed_documents(input)
            return LangChainOpenAIEmbeddingFunction(openai_key)
            
        elif google_key:
            class LangChainGoogleEmbeddingFunction(EmbeddingFunction):
                def __init__(self, api_key: str):
                    from langchain_google_genai import GoogleGenerativeAIEmbeddings
                    self.embedder = GoogleGenerativeAIEmbeddings(
                        google_api_key=api_key,
                        model="models/embedding-001"
                    )
                def __call__(self, input: Documents) -> Embeddings:
                    return self.embedder.embed_documents(input)
            return LangChainGoogleEmbeddingFunction(google_key)
        else:
            # Fall back to Chroma's default sentence-transformers model
            # Note: sentence-transformers is downloaded locally.
            from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
            return SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

    # --- Document Knowledge Base RAG Operations ---
    
    def add_documents(self, documents: List[Document]):
        """Adds text chunks to the alphavest_documents collection."""
        ids = []
        documents_text = []
        metadatas = []
        
        for idx, doc in enumerate(documents):
            # Unique ID based on filename, page, and chunk index
            fname = doc.metadata.get("filename", "unknown").replace(" ", "_")
            page = doc.metadata.get("page", "0")
            unique_id = f"{fname}_p{page}_c{idx}"
            
            ids.append(unique_id)
            documents_text.append(doc.page_content)
            
            # Chroma expects basic metadata types (str, int, float, bool)
            meta = {k: v for k, v in doc.metadata.items() if isinstance(v, (str, int, float, bool))}
            metadatas.append(meta)
            
        if ids:
            self.doc_collection.upsert(
                ids=ids,
                documents=documents_text,
                metadatas=metadatas
            )

    def query_documents(self, query: str, n_results: int = 5, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Queries the PDF knowledge base collection."""
        # Convert filter format if specified
        where_filter = None
        if filters:
            # simple filter mapping
            where_filter = {k: v for k, v in filters.items()}
            
        results = self.doc_collection.query(
            query_texts=[query],
            n_results=n_results,
            where=where_filter
        )
        
        formatted_results = []
        if results and "documents" in results and results["documents"]:
            docs = results["documents"][0]
            metas = results["metadatas"][0]
            ids = results["ids"][0]
            distances = results.get("distances", [[]])[0]
            
            for i in range(len(docs)):
                formatted_results.append({
                    "id": ids[i],
                    "content": docs[i],
                    "metadata": metas[i],
                    "distance": distances[i] if i < len(distances) else 0.0
                })
        return formatted_results

    def get_processed_files(self) -> List[str]:
        """Returns a list of unique filenames currently indexed in the knowledge base."""
        all_metadata = self.doc_collection.get(include=["metadatas"])
        if not all_metadata or "metadatas" not in all_metadata or not all_metadata["metadatas"]:
            return []
        filenames = set()
        for meta in all_metadata["metadatas"]:
            if meta and "filename" in meta:
                filenames.add(meta["filename"])
        return list(filenames)

    def get_collection_stats(self) -> Dict[str, int]:
        """Returns the document and chunk count of the knowledge base."""
        count = self.doc_collection.count()
        files = len(self.get_processed_files())
        return {
            "documents_processed": files,
            "chunks_created": count
        }

    # --- Short/Long User Memory Vector Operations ---

    def add_user_preference_fact(self, fact_id: str, fact_text: str, metadata: Dict[str, Any] = None):
        """Adds a fact about user preference to alphavest_memory vector store."""
        meta = metadata or {}
        self.mem_collection.upsert(
            ids=[fact_id],
            documents=[fact_text],
            metadatas=[meta]
        )

    def query_user_preferences(self, query: str, n_results: int = 3) -> List[str]:
        """Retrieves related user preference facts from vector store."""
        results = self.mem_collection.query(
            query_texts=[query],
            n_results=n_results
        )
        facts = []
        if results and "documents" in results and results["documents"]:
            facts = results["documents"][0]
        return facts
        
    def clear_all(self):
        """Wipes collections for testing or system reset."""
        self.client.delete_collection("alphavest_documents")
        self.client.delete_collection("alphavest_memory")
        self.doc_collection = self.client.get_or_create_collection(
            name="alphavest_documents",
            embedding_function=self.embedding_function
        )
        self.mem_collection = self.client.get_or_create_collection(
            name="alphavest_memory",
            embedding_function=self.embedding_function
        )
