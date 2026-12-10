import numpy as np
from scipy.spatial.distance import cosine
from typing import List
from .models import ContextFrame, PruningResult

class EntropyEngine:
    """Calculates Shannon entropy of token sequences to determine information density."""
    
    @staticmethod
    def calculate_entropy(text: str) -> float:
        if not text or len(set(text)) <= 1:
            return 0.0
        
        chars = list(text)
        _, counts = np.unique(chars, return_counts=True)
        probs = counts / len(chars)
        entropy = -np.sum(probs * np.log2(probs))
        return float(max(0.0, entropy))

class SimilarityEngine:
    """Calculates semantic redundancy using vector cosine distance."""
    
    @staticmethod
    def calculate_similarity(vec_a: List[float], vec_b: List[float]) -> float:
        # Returns 1.0 for identical, 0.0 for orthogonal
        dist = cosine(vec_a, vec_b)
        return float(max(0.0, min(1.0, 1.0 - dist)))

class PruningProcessor:
    def __init__(self, entropy_threshold: float = 2.5, similarity_threshold: float = 0.85):
        self.entropy_threshold = entropy_threshold
        self.similarity_threshold = similarity_threshold

    def process_frame(self, frame: ContextFrame, history: List[ContextFrame]) -> PruningResult:
        entropy = EntropyEngine.calculate_entropy(frame.content)
        
        max_sim = 0.0
        if history:
            similarities = [
                SimilarityEngine.calculate_similarity(frame.embedding, h.embedding) 
                for h in history[-5:]
            ]
            max_sim = max(similarities)

        # Decision Logic: Purge if both are very low, Summarize if similarity is high
        if entropy < (self.entropy_threshold * 0.5) and max_sim < 0.2:
            action = "purge"
        elif max_sim > self.similarity_threshold:
            action = "summarize"
        else:
            action = "keep"

        return PruningResult(
            frame_id=frame.frame_id,
            action=action,
            entropy_score=float(entropy),
            similarity_score=float(max_sim),
            token_savings=len(frame.content) // 4 if action != "keep" else 0
        )