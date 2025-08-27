# rag_system.py
"""
RAG (Retrieval-Augmented Generation) system for the AI Agent Collaboration Demo.
Provides document retrieval capabilities to enhance agent responses with relevant information.
"""

import os
import yaml
from typing import List, Dict, Any, Optional
from pathlib import Path

try:
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    from langchain_community.document_loaders import TextLoader, DirectoryLoader
    from langchain_community.vectorstores import Chroma
    from langchain_openai import OpenAIEmbeddings
    from langchain_community.embeddings import SentenceTransformerEmbeddings
    from langchain.schema import Document
    RAG_AVAILABLE = True
except ImportError:
    RAG_AVAILABLE = False
    print("WARNING: RAG dependencies not installed. Install with: pip install langchain langchain-openai langchain-community chromadb sentence-transformers")

class RAGSystem:
    """Retrieval-Augmented Generation system for document-based context retrieval."""
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize RAG system with configuration."""
        if not RAG_AVAILABLE:
            self.enabled = False
            self.initialized = False
            return
            
        self.config = config.get('rag', {})
        self.enabled = self.config.get('enabled', False)
        
        if not self.enabled:
            self.initialized = False
            return
            
        self.data_path = Path(self.config.get('data_directory', 'data'))
        self.chunk_size = self.config.get('chunk_size', 1000)
        self.chunk_overlap = self.config.get('chunk_overlap', 200)
        self.top_k = self.config.get('top_k', 3)
        
        # Initialize embeddings based on config
        embedding_type = self.config.get('embedding_type', 'sentence_transformer')
        if embedding_type == 'openai' and os.getenv('OPENAI_API_KEY'):
            self.embeddings = OpenAIEmbeddings()
        else:
            # Default to sentence transformers (works offline)
            model_name = self.config.get('embedding_model', 'all-MiniLM-L6-v2')
            self.embeddings = SentenceTransformerEmbeddings(model_name=model_name)
        
        self.vectorstore = None
        self.initialized = False
    
    def initialize(self) -> bool:
        """Initialize the RAG system by loading and indexing documents."""
        if not self.enabled:
            return False
            
        try:
            if not self.data_path.exists():
                print(f"INFO: Data directory '{self.data_path}' not found. Creating it...")
                self.data_path.mkdir(parents=True, exist_ok=True)
                print(f"INFO: Created data directory. Add .txt or .md files to enable RAG.")
                return False
            
            # Load documents from data directory
            documents = self._load_documents()
            if not documents:
                print(f"INFO: No documents found in '{self.data_path}'. Add .txt or .md files to enable RAG.")
                return False
            
            # Split documents into chunks
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap,
                separators=["\n\n", "\n", ". ", " ", ""]
            )
            chunks = text_splitter.split_documents(documents)
            
            # Create vector store
            persist_directory = self.config.get('persist_directory', 'data/vectorstore')
            self.vectorstore = Chroma.from_documents(
                documents=chunks,
                embedding=self.embeddings,
                persist_directory=persist_directory
            )
            
            self.initialized = True
            print(f"SUCCESS: RAG system initialized with {len(chunks)} chunks from {len(documents)} documents")
            return True
            
        except Exception as e:
            print(f"ERROR: Failed to initialize RAG system: {e}")
            self.enabled = False
            self.initialized = False
            return False
    
    def _load_documents(self) -> List[Document]:
        """Load all text documents from the data directory."""
        documents = []
        
        # Load .txt files
        try:
            txt_loader = DirectoryLoader(
                str(self.data_path),
                glob="**/*.txt",
                loader_cls=TextLoader,
                loader_kwargs={'encoding': 'utf-8'},
                silent_errors=True
            )
            txt_docs = txt_loader.load()
            documents.extend(txt_docs)
            if txt_docs:
                print(f"INFO: Loaded {len(txt_docs)} .txt files")
        except Exception as e:
            print(f"WARNING: Error loading .txt files: {e}")
        
        # Load .md files
        try:
            md_loader = DirectoryLoader(
                str(self.data_path),
                glob="**/*.md",
                loader_cls=TextLoader,
                loader_kwargs={'encoding': 'utf-8'},
                silent_errors=True
            )
            md_docs = md_loader.load()
            documents.extend(md_docs)
            if md_docs:
                print(f"INFO: Loaded {len(md_docs)} .md files")
        except Exception as e:
            print(f"WARNING: Error loading .md files: {e}")
        
        return documents
    
    def retrieve(self, query: str) -> List[Dict[str, Any]]:
        """Retrieve relevant documents for a query."""
        if not self.initialized or not self.vectorstore:
            return []
        
        try:
            # Retrieve relevant documents
            docs = self.vectorstore.similarity_search(query, k=self.top_k)
            
            # Format results
            results = []
            for doc in docs:
                results.append({
                    'content': doc.page_content.strip(),
                    'source': doc.metadata.get('source', 'unknown'),
                    'relevance_score': 'high'  # Chroma doesn't return scores by default
                })
            
            # Log RAG usage for verification
            if results:
                sources = [Path(r['source']).name for r in results]
                print(f"RAG: Retrieved {len(results)} chunks from: {', '.join(sources)}")
                print(f"RAG: Query was: '{query[:100]}{'...' if len(query) > 100 else ''}'")
            
            return results
            
        except Exception as e:
            print(f"ERROR: RAG retrieval failed: {e}")
            return []
    
    def get_context(self, query: str) -> str:
        """Get formatted context string for agent prompts."""
        if not self.initialized:
            return ""
        
        results = self.retrieve(query)
        if not results:
            return ""
        
        context_parts = []
        context_parts.append("=== RELEVANT REFERENCE INFORMATION ===")
        
        for i, result in enumerate(results, 1):
            source = Path(result['source']).name if result['source'] != 'unknown' else 'Data'
            context_parts.append(f"\n[Reference {i} - {source}]")
            context_parts.append(result['content'])
        
        context_parts.append("\n=== END REFERENCE INFORMATION ===")
        context_parts.append("\nUse this reference information to inform your response when relevant.")
        
        context_string = "\n".join(context_parts)
        print(f"RAG: Injected {len(context_string)} characters of context from {len(results)} sources")
        
        return context_string
    
    def get_source_summary(self) -> Dict[str, Any]:
        """Get summary of loaded documents for verification."""
        if not self.initialized:
            return {"status": "not_initialized", "documents": []}
        
        # Get document info from vector store
        collection = self.vectorstore._collection
        doc_count = collection.count()
        
        # Get unique sources
        all_docs = collection.get()
        sources = set()
        for metadata in all_docs.get('metadatas', []):
            if metadata and 'source' in metadata:
                sources.add(Path(metadata['source']).name)
        
        return {
            "status": "active",
            "total_chunks": doc_count,
            "source_files": list(sources),
            "embedding_model": getattr(self.embeddings, 'model_name', 'unknown')
        }
    
    def is_available(self) -> bool:
        """Check if RAG system is available and initialized."""
        return self.enabled and self.initialized
    
    def get_status(self) -> str:
        """Get human-readable status of the RAG system."""
        if not RAG_AVAILABLE:
            return "RAG dependencies not installed"
        elif not self.enabled:
            return "RAG disabled in configuration"
        elif not self.initialized:
            return "RAG enabled but no documents found"
        else:
            return "RAG active and ready"
