import unittest
import uuid
from datetime import datetime
from pydantic import ValidationError
from agent_context_pruning_engine.models import ContextFrame, PruningResult
from agent_context_pruning_engine.core import EntropyEngine, SimilarityEngine

class TestValidation(unittest.TestCase):
    """Exhaustive validation suite for agent-context-pruning-engine."""

    def test_context_frame_valid_instantiation(self):
        """Test successful creation of ContextFrame with valid data."""
        frame = ContextFrame(
            session_id="test-session",
            content="Hello world",
            embedding=[0.1, 0.2, 0.3]
        )
        self.assertIsInstance(frame.frame_id, uuid.UUID)
        self.assertEqual(frame.session_id, "test-session")
        self.assertEqual(len(frame.embedding), 3)

    def test_context_frame_missing_required_fields(self):
        """Test Pydantic validation error when required fields are missing."""
        with self.assertRaises(ValidationError):
            # Missing session_id and content
            ContextFrame(embedding=[0.1])

    def test_context_frame_invalid_embedding_type(self):
        """Test validation error when embedding is not a list of floats."""
        with self.assertRaises(ValidationError):
            ContextFrame(
                session_id="s1",
                content="data",
                embedding="not-a-list"
            )

    def test_pruning_result_schema_enforcement(self):
        """Test strict schema enforcement for PruningResult."""
        result = PruningResult(
            frame_id=uuid.uuid4(),
            action="keep",
            entropy_score=1.5,
            similarity_score=0.2,
            token_savings=0
        )
        self.assertEqual(result.action, "keep")
        self.assertIsInstance(result.entropy_score, float)

    def test_pruning_result_invalid_types(self):
        """Test Pydantic type coercion failure for PruningResult."""
        with self.assertRaises(ValidationError):
            PruningResult(
                frame_id="not-a-uuid",
                action="keep",
                entropy_score="high",
                similarity_score=0.5,
                token_savings=10
            )

    def test_entropy_engine_empty_input(self):
        """Test EntropyEngine handles empty strings gracefully."""
        score = EntropyEngine.calculate_entropy("")
        self.assertEqual(score, 0.0)

    def test_entropy_engine_calculation_bounds(self):
        """Test entropy calculation returns non-negative values."""
        score = EntropyEngine.calculate_entropy("test content")
        self.assertGreaterEqual(score, 0.0)

    def test_similarity_engine_identical_vectors(self):
        """Test SimilarityEngine returns 1.0 for identical vectors."""
        vec = [0.1, 0.2, 0.3]
        score = SimilarityEngine.calculate_similarity(vec, vec)
        self.assertAlmostEqual(score, 1.0, places=5)

    def test_similarity_engine_orthogonal_vectors(self):
        """Test SimilarityEngine returns 0.0 for orthogonal vectors."""
        vec_a = [1.0, 0.0]
        vec_b = [0.0, 1.0]
        score = SimilarityEngine.calculate_similarity(vec_a, vec_b)
        self.assertAlmostEqual(score, 0.0, places=5)

    def test_context_frame_timestamp_auto_generation(self):
        """Test that timestamp is automatically generated."""
        frame = ContextFrame(
            session_id="test",
            content="test",
            embedding=[0.0]
        )
        self.assertIsInstance(frame.timestamp, datetime)
        self.assertLess((datetime.utcnow() - frame.timestamp).total_seconds(), 1.0)

if __name__ == "__main__":
    unittest.main()