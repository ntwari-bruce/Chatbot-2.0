"""
Flask routes for RAG chatbot service.
"""
import logging
from typing import Dict, Any, List
from flask import Flask, request, jsonify
from pydantic import BaseModel, ValidationError
from openai import OpenAI

from .config import settings
from .retriever import retriever

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize OpenAI client for answer generation
openai_client = OpenAI(api_key=settings.openai_api_key)

class AskRequest(BaseModel):
    """Request model for /ask endpoint."""
    question: str
    top_k: int = None

def generate_answer(question: str, relevant_chunks: List[Dict[str, Any]]) -> str:
    """
    Generate a complete, polished answer using LLM from retrieved chunks.
    
    Args:
        question: The user's question
        relevant_chunks: List of relevant retrieved chunks with their metadata
    
    Returns:
        A complete, well-formatted answer string
    """
    # Combine chunk texts with their source information
    context_parts = []
    for i, chunk in enumerate(relevant_chunks[:5], 1):  # Use top 5 chunks for context
        chunk_info = f"[Source {i} - {chunk.get('section_title', 'Unknown')}, pages {chunk.get('page_start', '?')}-{chunk.get('page_end', '?')}]:\n{chunk['text']}"
        context_parts.append(chunk_info)
    
    context = "\n\n".join(context_parts)
    
    # Create a prompt for the LLM
    system_prompt = """You are a helpful assistant that answers questions based on provided context from a student handbook. 
Your task is to provide a complete, well-written, and accurate answer based solely on the information provided in the context.
- Answer the question directly and completely
- Use clear, professional language
- If the context doesn't fully answer the question, say so
- Do not make up information that isn't in the context
- Ensure your answer is complete and doesn't end mid-sentence"""
    
    user_prompt = f"""Based on the following context from the student handbook, please answer this question:

Question: {question}

Context from handbook:
{context}

Please provide a complete and well-formatted answer based on the context above."""
    
    try:
        response = openai_client.chat.completions.create(
            model=settings.teacher_model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3,  # Lower temperature for more consistent, factual answers
            max_tokens=1000   # Allow enough tokens for complete answers
        )
        
        answer = response.choices[0].message.content.strip()
        return answer
    
    except Exception as e:
        logger.error(f"Error generating answer with LLM: {str(e)}")
        # Fallback to simple concatenation if LLM fails
        if relevant_chunks:
            return f"Based on the handbook: {relevant_chunks[0]['text']}"
        return "I encountered an error while generating the answer. Please try again."

def create_app() -> Flask:
    """Create and configure Flask app."""
    app = Flask(__name__)
    
    @app.route("/health", methods=["GET"])
    def health():
        """Health check endpoint."""
        return jsonify({"status": "ok"})
    
    @app.route("/ask", methods=["POST"])
    def ask():
        """Main RAG endpoint for chatbot responses."""
        try:
            # Validate request
            try:
                req_data = AskRequest(**request.json)
            except ValidationError as e:
                return jsonify({"error": f"Invalid request: {e}"}), 400
            
            if not req_data.question.strip():
                return jsonify({"error": "Question cannot be empty"}), 400
            
            # Retrieve relevant chunks
            hits = retriever.retrieve(req_data.question, req_data.top_k)
            
            if not hits:
                return jsonify({
                    "answer": "I couldn't find relevant information in the handbook to answer your question.",
                    "sources": [],
                    "top_k_used": 0
                })
            
            # Analyze retrieved chunks for answer relevance using general approach
            relevant_hits = []
            question_lower = req_data.question.lower()
            
            # Extract meaningful keywords from question (remove stop words)
            stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'what', 'is', 'are', 'how', 'when', 'where', 'why', 'who', 'can', 'do', 'does', 'will', 'would', 'should', 'could'}
            question_words = [word.strip('.,!?') for word in question_lower.split()]
            question_keywords = [word for word in question_words if word not in stop_words and len(word) > 2]
            
            for hit in hits:
                chunk_text_lower = hit['text'].lower()
                
                # Calculate relevance score using multiple factors
                relevance_score = 0
                
                # 1. Direct keyword matching (weighted by keyword importance)
                keyword_matches = 0
                for keyword in question_keywords:
                    if keyword in chunk_text_lower:
                        # Longer keywords get higher weight
                        keyword_matches += len(keyword) * 0.5
                
                relevance_score += keyword_matches
                
                # 2. Semantic similarity bonus (using FAISS score as base)
                # Higher FAISS similarity scores indicate better semantic match
                faiss_score = hit.get('score', 0)
                relevance_score += faiss_score * 10  # Scale FAISS score
                
                # 3. Content quality indicators
                chunk_length = len(hit['text'])
                
                # Prefer chunks with reasonable length (not too short, not too long)
                if 100 <= chunk_length <= 1000:
                    relevance_score += 2
                elif chunk_length > 1000:
                    relevance_score += 1
                
                # 4. Section title relevance
                section_title = hit.get('section_title', '').lower()
                for keyword in question_keywords:
                    if keyword in section_title:
                        relevance_score += 3  # Section title matches are important
                
                # 5. Minimum threshold check
                # Only consider chunks that meet minimum relevance
                if relevance_score >= 5:  # Adjustable threshold
                    relevant_hits.append((hit, relevance_score))
            
            # Sort by relevance score (highest first)
            relevant_hits.sort(key=lambda x: x[1], reverse=True)
            
            # If no chunks meet relevance threshold, return "not found"
            if not relevant_hits:
                return jsonify({
                    "answer": "I couldn't find relevant information in the handbook to answer your question.",
                    "sources": [],
                    "top_k_used": len(hits)
                })
            
            # Extract just the hit dictionaries (without scores) for answer generation
            relevant_chunks = [hit for hit, score in relevant_hits]
            
            # Generate a complete, polished answer using LLM
            answer = generate_answer(req_data.question, relevant_chunks)
            
            # Format sources from relevant hits only (up to top 3)
            sources = []
            for hit, score in relevant_hits[:3]:
                sources.append({
                    "chunk_id": hit["chunk_id"],
                    "doc": hit["doc_id"],
                    "pages": f"pp.{hit['page_start']}–{hit['page_end']}",
                    "section_title": hit["section_title"],
                    "source_locator": hit["source_locator"]
                })
            
            # Log minimal info
            logger.info(f"Question: {req_data.question[:50]}..., retrieved {len(hits)} chunks")
            
            # Return response
            return jsonify({
                "answer": answer,
                "sources": sources,
                "top_k_used": len(hits)
            })
        
        except Exception as e:
            logger.error(f"Error in /ask: {str(e)}")
            return jsonify({"error": str(e)}), 500
    
    return app