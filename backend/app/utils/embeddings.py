"""Embedding utilities using OpenAI API."""
from typing import List, Optional
import openai
from functools import lru_cache
import hashlib
import json

from ..config import settings


class EmbeddingCache:
    """Simple in-memory cache for embeddings."""
    _cache: dict[str, List[float]] = {}
    
    @staticmethod
    def _get_key(text: str) -> str:
        """Generate cache key from text."""
        return hashlib.md5(text.encode()).hexdigest()
    
    @staticmethod
    def get(text: str) -> Optional[List[float]]:
        """Get embedding from cache."""
        key = EmbeddingCache._get_key(text)
        return EmbeddingCache._cache.get(key)
    
    @staticmethod
    def set(text: str, embedding: List[float]):
        """Store embedding in cache."""
        key = EmbeddingCache._get_key(text)
        EmbeddingCache._cache[key] = embedding


def get_embedding(text: str, use_cache: bool = True) -> List[float]:
    """
    Get embedding for text using OpenAI API.
    
    Args:
        text: Text to embed
        use_cache: Whether to use caching
        
    Returns:
        List of floats representing the embedding vector
    """
    if not text or not text.strip():
        raise ValueError("Text cannot be empty")
    
    # Check cache
    if use_cache:
        cached = EmbeddingCache.get(text)
        if cached:
            return cached
    
    # Get embedding from OpenAI
    if not settings.OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY not set")
    
    client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
    
    response = client.embeddings.create(
        model=settings.OPENAI_EMBEDDING_MODEL,
        input=text,
    )
    
    embedding = response.data[0].embedding
    
    # Cache the result
    if use_cache:
        EmbeddingCache.set(text, embedding)
    
    return embedding


def get_embeddings_batch(texts: List[str], use_cache: bool = True) -> List[List[float]]:
    """
    Get embeddings for multiple texts.
    
    Args:
        texts: List of texts to embed
        use_cache: Whether to use caching
        
    Returns:
        List of embedding vectors
    """
    if not texts:
        return []
    
    # Filter out empty texts
    valid_texts = [t for t in texts if t and t.strip()]
    if not valid_texts:
        return []
    
    # Check cache for each text
    embeddings = []
    texts_to_fetch = []
    indices_to_fetch = []
    
    for i, text in enumerate(valid_texts):
        if use_cache:
            cached = EmbeddingCache.get(text)
            if cached:
                embeddings.append((i, cached))
                continue
        
        texts_to_fetch.append(text)
        indices_to_fetch.append(i)
    
    # Fetch missing embeddings
    if texts_to_fetch:
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not set")
        
        client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        
        response = client.embeddings.create(
            model=settings.OPENAI_EMBEDDING_MODEL,
            input=texts_to_fetch,
        )
        
        # Store fetched embeddings
        for idx, embedding_data in zip(indices_to_fetch, response.data):
            embedding = embedding_data.embedding
            embeddings.append((idx, embedding))
            
            if use_cache:
                EmbeddingCache.set(texts_to_fetch[indices_to_fetch.index(idx)], embedding)
    
    # Sort by original index and return just embeddings
    embeddings.sort(key=lambda x: x[0])
    return [emb for _, emb in embeddings]

