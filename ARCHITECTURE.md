# Initial Architecture (Provisional)

This is a planning document, not a claim that the architecture has been implemented.

## Intended data flow
1. Import a document (initially PDF).
2. Extract text while preserving page numbers and source metadata.
3. Split text into small chunks.
4. Create embeddings locally where feasible.
5. Store chunk text, page references, and vectors in a lightweight index.
6. Retrieve relevant chunks for a user query.
7. Display evidence with document name and page number.
8. Optionally pass retrieved evidence to a small local language model to generate an answer.

## Design priorities
- Android-first; offline operation is the final acceptance target.
- Fit within a 4 GB RAM device; avoid assuming desktop-class resources.
- Prefer incremental processing and small batches.
- Preserve original document/page traceability.
- Separate ingestion, indexing, retrieval, and answer generation so each can be tested independently.
- Keep a keyword-search fallback if embedding inference is unavailable.

## Provisional components
| Layer | Initial direction | Status |
|---|---|---|
| Interface | Minimal mobile-friendly web UI initially | Not implemented |
| Document ingestion | PDF text extraction | Not implemented |
| Chunking | Page-aware chunks with overlap | Not implemented |
| Index | Lightweight local database | Not selected |
| Embeddings | Small quantized/local embedding model | Not selected |
| Retrieval | Keyword + semantic/hybrid search | Not implemented |
| Answering | Optional local LLM | Not selected |

## Decisions deliberately postponed
- Python vs native Android implementation for final app.
- SQLite/FTS vs a vector database.
- Exact embedding model and dimensions.
- OCR engine for scanned PDFs.
- Local LLM model and context size.

These choices must be based on small tests and actual device constraints, not assumptions.
