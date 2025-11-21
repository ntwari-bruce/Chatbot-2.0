"""
FAISS-based retrieval system for RAG data collection.
"""
import json
import os
from typing import List, Dict, Any
import numpy as np
import faiss
from openai import OpenAI

from .config import settings


class Retriever:
    """Handles embedding queries and retrieving relevant chunks."""
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.index = None
        self.id_to_meta = {}
        self.chunk_text = {}
        self._load_artifacts()
    
    def _load_artifacts(self):
        """Load FAISS index, metadata, and chunk texts."""
        # Load FAISS index
        if not os.path.exists(settings.index_path):
            raise FileNotFoundError(f"FAISS index not found: {settings.index_path}")
        self.index = faiss.read_index(settings.index_path)
        
        # Load metadata
        if not os.path.exists(settings.meta_path):
            raise FileNotFoundError(f"Metadata file not found: {settings.meta_path}")
        with open(settings.meta_path, "r", encoding="utf-8") as f:
            for line in f:
                meta = json.loads(line)
                self.id_to_meta[meta["int_id"]] = meta
        
        # Load chunk texts
        if not os.path.exists(settings.chunks_jsonl):
            raise FileNotFoundError(f"Chunks file not found: {settings.chunks_jsonl}")
        with open(settings.chunks_jsonl, "r", encoding="utf-8") as f:
            for line in f:
                chunk = json.loads(line)
                self.chunk_text[chunk["chunk_id"]] = chunk["text"]
    
    def embed_query(self, query: str) -> np.ndarray:
        """Embed query using OpenAI and L2 normalize."""
        response = self.client.embeddings.create(
            model=settings.embed_model,
            input=[query]
        )
        embedding = np.array([response.data[0].embedding], dtype="float32")
        faiss.normalize_L2(embedding)
        return embedding
    
    def retrieve(self, query: str, top_k: int = None) -> List[Dict[str, Any]]:
        """Retrieve top-k relevant chunks for a query."""
        if top_k is None:
            top_k = settings.top_k
        
        # Embed query
        query_embedding = self.embed_query(query)
        
        # Search FAISS
        scores, int_ids = self.index.search(query_embedding, top_k)
        
        # Build results
        results = []
        for score, int_id in zip(scores[0], int_ids[0]):
            if int_id in self.id_to_meta:
                meta = self.id_to_meta[int_id]
                chunk_id = meta["chunk_id"]
                
                if chunk_id in self.chunk_text:
                    results.append({
                        "chunk_id": chunk_id,
                        "doc_id": meta["doc_id"],
                        "section_title": meta["section_title"],
                        "page_start": meta["page_start"],
                        "page_end": meta["page_end"],
                        "source_locator": meta["source_locator"],
                        "text": self.chunk_text[chunk_id],
                        "score": float(score)
                    })
        
        return results

# Global retriever instance
retriever = Retriever()