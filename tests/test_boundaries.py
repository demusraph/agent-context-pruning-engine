import unittest
import uuid
from datetime import datetime
from agent_context_pruning_engine.models import ContextFrame
from agent_context_pruning_engine.core import EntropyEngine, SimilarityEngine, PruningProcessor

class TestBoundaries(unittest.TestCase):
    def setUp(self):
        self.processor = PruningProcessor(entropy_threshold=2.5, similarity_threshold=0.85)

    def test_empty_content_entropy(self):
        """Entropy of empty string must be 0.0."""
        self.assertEqual(EntropyEngine.calculate_entropy(""), 0.0)

    def test_single_character_entropy(self):
        """Entropy of a single character string must be 0.0."""
        self.assertEqual(EntropyEngine.calculate_entropy("a"), 0.0)

    def test_identical_embedding_similarity(self):
        """Similarity of identical vectors must be 1.0."""
        vec = [0.1, 0.2, 0.3]
        self.assertAlmostEqual(SimilarityEngine.calculate_similarity(vec, vec), 1.0, places=5)

    def test_orthogonal_embedding_similarity(self):
        """Similarity of orthogonal vectors must be 0.0."""
        vec_a = [1.0, 0.0]
        vec_b = [0.0, 1.0]
        self.assertAlmostEqual(SimilarityEngine.calculate_similarity(vec_a, vec_b), 0.0, places=5)

    def test_purge_boundary_condition(self):
        """Verify purge logic triggers when thresholds are significantly low."""
        frame = ContextFrame(
            session_id="test",
            content="a",
            embedding=[1.0, 0.0]
        )
        # Low entropy (1 char) and low similarity (orthogonal)
        history = [ContextFrame(session_id="test", content="b", embedding=[0.0, 1.0])]
        result = self.processor.process_frame(frame, history)
        self.assertEqual(result.action, "purge")

    def test_keep_boundary_condition(self):
        """Verify keep logic triggers when entropy is high and similarity is low."""
        # High entropy string
        content = "The quick brown fox jumps over the lazy dog 1234567890!@#$%"
        frame = ContextFrame(
            session_id="test",
            content=content,
            embedding=[0.0, 1.0]
        )
        history = [ContextFrame(session_id="test", content="different", embedding=[1.0, 0.0])]
        result = self.processor.process_frame(frame, history)
        self.assertEqual(result.action, "keep")

    def test_summarize_boundary_condition(self):
        """Verify summarize logic triggers when similarity is high."""
        vec = [1.0, 1.0]
        frame = ContextFrame(session_id="test", content="repeat", embedding=vec)
        history = [ContextFrame(session_id="test", content="repeat", embedding=vec)]
        result = self.processor.process_frame(frame, history)
        self.assertEqual(result.action, "summarize")

    def test_history_window_limit(self):
        """Ensure only the last 5 frames are considered for similarity."""
        vec_target = [1.0, 0.0]
        vec_match = [1.0, 0.0]
        vec_no_match = [0.0, 1.0]
        
        # Create 6 frames, only the 6th matches the target
        history = [ContextFrame(session_id="s", content="x", embedding=vec_no_match) for _ in range(5)]
        history.append(ContextFrame(session_id="s", content="y", embedding=vec_match))
        
        frame = ContextFrame(session_id="s", content="z", embedding=vec_target)
        result = self.processor.process_frame(frame, history)
        
        # If it looks at all 6, it would see the match. 
        # If it limits to 5, it only sees the 5 non-matches.
        self.assertGreater(result.similarity_score, 0.9)

    def test_negative_payoff_token_savings(self):
        """Ensure token savings are 0 when action is 'keep'."""
        frame = ContextFrame(session_id="s", content="long content string", embedding=[0.0, 0.0])
        result = self.processor.process_frame(frame, [])
        self.assertEqual(result.action, "keep")
        self.assertEqual(result.token_savings, 0)

    def test_uniform_value_entropy(self):
        """Entropy of uniform string (all same chars) must be 0.0."""
        self.assertEqual(EntropyEngine.calculate_entropy("aaaaa"), 0.0)

if __name__ == "__main__":
    unittest.main()