"""Service for ranking papers using k-NN similarity."""
from typing import List, Tuple
import numpy as np
from sqlalchemy.orm import Session

from ..models.paper import Paper
from ..utils.embeddings import get_embedding, get_embeddings_batch


class RankingService:
    """Service for ranking papers by semantic similarity."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def rank_papers(self, query: str, papers: List[Paper], top_k: int = 10) -> List[Tuple[Paper, float]]:
        """
        Rank papers by semantic similarity to query.
        
        Args:
            query: Search query
            papers: List of papers to rank
            top_k: Number of top results to return
            
        Returns:
            List of (Paper, score) tuples, sorted by score (descending)
        """
        if not papers:
            return []
        
        # Get query embedding
        try:
            query_embedding = get_embedding(query)
        except Exception as e:
            print(f"Error getting query embedding: {e}")
            return [(paper, 0.0) for paper in papers]
        
        # Get or compute paper embeddings
        paper_embeddings = []
        papers_to_embed = []
        
        for paper in papers:
            if paper.embedding:
                paper_embeddings.append(paper.embedding)
            else:
                # Need to compute embedding
                text_to_embed = paper.abstract or paper.title or ""
                if not text_to_embed:
                    paper_embeddings.append(None)
                    papers_to_embed.append((paper, None))
                    continue
                
                try:
                    embedding = get_embedding(text_to_embed)
                    paper.embedding = embedding
                    paper_embeddings.append(embedding)
                    self.db.commit()
                except Exception as e:
                    print(f"Error embedding paper {paper.id}: {e}")
                    paper_embeddings.append(None)
                    papers_to_embed.append((paper, None))
        
        # Compute similarities
        scores = []
        query_vec = np.array(query_embedding)
        
        for paper, embedding in zip(papers, paper_embeddings):
            if embedding is None:
                scores.append((paper, 0.0))
                continue
            
            # Cosine similarity
            paper_vec = np.array(embedding)
            similarity = np.dot(query_vec, paper_vec) / (
                np.linalg.norm(query_vec) * np.linalg.norm(paper_vec)
            )
            scores.append((paper, float(similarity)))
        
        # Sort by score (descending)
        scores.sort(key=lambda x: x[1], reverse=True)
        
        return scores[:top_k]
    
    def rerank_with_keywords(self, query: str, scored_papers: List[Tuple[Paper, float]], 
                            keyword_boost: float = 0.2) -> List[Tuple[Paper, float]]:
        """
        Re-rank papers using keyword matching boost.
        
        Args:
            query: Search query
            scored_papers: List of (Paper, score) tuples
            keyword_boost: Boost factor for keyword matches
            
        Returns:
            Re-ranked list of (Paper, score) tuples
        """
        query_lower = query.lower()
        query_words = set(query_lower.split())
        
        reranked = []
        for paper, score in scored_papers:
            # Check for keyword matches in title and abstract
            title_lower = (paper.title or "").lower()
            abstract_lower = (paper.abstract or "").lower()
            
            title_matches = sum(1 for word in query_words if word in title_lower)
            abstract_matches = sum(1 for word in query_words if word in abstract_lower)
            
            # Boost score based on keyword matches
            boost = (title_matches * 2 + abstract_matches) * keyword_boost
            new_score = score + boost
            
            reranked.append((paper, new_score))
        
        # Re-sort by new score
        reranked.sort(key=lambda x: x[1], reverse=True)
        
        return reranked

