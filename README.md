## RAG Pipeline


Cleaning

* Remove obvious PDF noise: page numbers, repeated headers/footers, etc.
* Conversation assumption: speakers alternate line by line.
* Validate this assumption on extracted text first.

Chunking

- Conversation: 4 turns → fallback to 4 turns with overlap.
- Book: Chapter → Section → Paragraphs → Chunks.
- Numbered documents: Split by top-level numbered sections.
- Check-in guidelines: Split by numbered item.
- Topic documents: Topic + its content = one chunk.

These are the initial strategies and will be validated against the actual extracted documents.

## Runbook

Setup (one time): ```cd backend && docker compose up -d```

Starts postgres + embedder. First run downloads the bge-m3 model, can take a while.

Bulk ingest the corpus (one time, from repo root, after compose is up):
```
uv run python bulk_ingest.py
```

Query manually:
```
uv run python main.py query --question "..."
```

Run the API server:
`OPENAI_API_KEY` is in `backend/.env`:
```
cd backend && docker compose up backend
```

Run the frontend:
```
cd frontend && npm run dev
```
