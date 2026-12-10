# ARCHITECTURE.md: ContextSieve

## 1. High-Level System Topology

ContextSieve operates as a non-blocking middleware interceptor between the Agent Orchestrator and the LLM Provider. It treats the context window as a finite resource, applying information-theoretic pruning to maintain high-entropy, high-utility trajectory nodes.

```mermaid
graph TD
    A[Agent Orchestrator] -->|Raw Context| B[ContextSieve Middleware]
    subgraph "ContextSieve Core"
        B --> C[Ingestion Buffer]
        C --> D[Entropy/Similarity Engine]
        D --> E[SQLite State Store]
        D --> F[Pruning Logic]
    end
    F -->|Optimized Context| G[LLM Provider API]
    G -->|Response| A
    E -.->|Historical Context| D
```

## 2. Tech Stack Rationale

*   **Python 3.11+**: Utilizes `TaskGroup` for concurrent pruning and `Self` type hinting for fluent API construction.
*   **Pydantic v2**: Core data validation layer. Leverages Rust-based serialization for high-throughput schema enforcement on large context buffers.
*   **FastAPI**: Asynchronous-first framework for the middleware API, utilizing `Depends` for dependency injection of pruning strategies.
*   **SQLite (with `aiosqlite`)**: Local-first persistence. Used for long-term trajectory storage and vector-index caching without the overhead of a dedicated vector DB.
*   **SciPy/NumPy**: Vectorized cosine similarity calculations. Chosen for deterministic, high-performance linear algebra operations on embedding arrays.
*   **Tailwind CSS**: Utility-first dashboard for real-time visualization of entropy decay and token compression ratios.

## 3. Module & Directory Layout

```text
contextsieve/
├── api/                # FastAPI routes and dependency injection
├── core/
│   ├── entropy.py      # Shannon entropy calculations for token sequences
│   ├── similarity.py   # SciPy-based cosine similarity pruning
│   └── buffer.py       # Sliding window and priority queue logic
├── db/
│   ├── models.py       # Pydantic schemas and SQLModel definitions
│   └── repository.py   # Async SQLite operations
├── dashboard/          # Tailwind/HTMX frontend assets
├── agents/             # Agent-specific pruning configuration profiles
└── main.py             # Application entry point
```

## 4. Data Flow & Component Interaction

1.  **Ingestion**: The `Agent Orchestrator` pushes a `ContextFrame` (Pydantic model) to the middleware.
2.  **Vectorization**: The `SimilarityEngine` generates embeddings for the incoming frame.
3.  **Entropy Scoring**: The `EntropyEngine` calculates the information density of the frame relative to the existing `TrajectoryStore`.
4.  **Pruning Decision**:
    *   If `Entropy < Threshold` AND `Similarity > Threshold`: Frame is marked for compression (summarization).
    *   If `Entropy < Threshold` AND `Similarity < Threshold`: Frame is purged.
    *   Else: Frame is retained in the active buffer.
5.  **Persistence**: The `Repository` asynchronously commits the pruned state to SQLite.
6.  **Egress**: The optimized `ContextFrame` is serialized and forwarded to the LLM provider.

## 5. Security & Boundary Isolation

*   **Memory Isolation**: Each agent session is assigned a unique `SessionID` mapped to a SQLite database file, preventing cross-agent context leakage.
*   **Input Sanitization**: All incoming context frames are validated against strict Pydantic schemas to prevent injection attacks (e.g., prompt injection via malformed metadata).
*   **Rate Limiting**: Middleware implements `TokenBucket` rate limiting on the egress point to prevent cost-overruns during high-entropy recursive loops.
*   **Ephemeral Storage**: The `SQLite` store is configured with `PRAGMA journal_mode=WAL` and `PRAGMA synchronous=NORMAL` for performance, with an automated TTL (Time-to-Live) cleanup task for stale session data.
*   **Dependency Pinning**: All third-party dependencies are pinned via `poetry.lock` with mandatory hash verification to prevent supply-chain compromise.