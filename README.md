# Book Intelligence Platform

A full-stack Document Intelligence Platform for books with:

- Django REST Framework backend
- React + Tailwind frontend
- Book scraping using `requests` and `BeautifulSoup`
- AI enrichment for summary, genre, sentiment, and recommendations
- RAG question answering with SentenceTransformers and FAISS

## Project Structure

```text
book-intelligence-platform
├── backend
│   ├── books
│   ├── config
│   ├── manage.py
│   └── requirements.txt
├── frontend
│   ├── src
│   ├── package.json
│   ├── tailwind.config.js
│   └── vite.config.js
└── README.md
```

## Backend Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

Optional environment variables:

```bash
set OPENAI_API_KEY=your_key_here
set DJANGO_DEBUG=True
```

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The React app runs on `http://127.0.0.1:5173` and expects the API at `http://127.0.0.1:8000/api`.

## Example API Requests

### Scrape books

```bash
curl -X POST http://127.0.0.1:8000/api/scrape-books/ ^
  -H "Content-Type: application/json" ^
  -d "{\"query\":\"fantasy\",\"limit\":10}"
```

### List books

```bash
curl http://127.0.0.1:8000/api/books/
```

### Upload a book

```bash
curl -X POST http://127.0.0.1:8000/api/upload-book/ ^
  -H "Content-Type: application/json" ^
  -d "{\"title\":\"Dune\",\"author\":\"Frank Herbert\",\"description\":\"A noble family becomes entangled in politics and prophecy on the desert planet Arrakis.\",\"rating\":4.8,\"review_count\":1250,\"book_url\":\"https://example.com/dune\"}"
```

### Ask a question

```bash
curl -X POST http://127.0.0.1:8000/api/ask-question/ ^
  -H "Content-Type: application/json" ^
  -d "{\"question\":\"What is this book about?\"}"
```

Expected response:

```json
{
  "answer": "A context-grounded answer generated from matching book chunks.",
  "sources": ["Dune"]
}
```

## Architecture

### Backend

- `books/models.py` stores the core book record.
- `books/scraper.py` scrapes public data from Open Library search.
- `books/ai_engine.py` creates summaries, genre labels, sentiment tags, and recommendations.
- `books/rag_pipeline.py` chunks descriptions, embeds them with SentenceTransformers, stores vectors in FAISS, and answers questions using retrieved context.
- `books/views.py` exposes REST endpoints for listing books, uploading records, scraping, recommendations, and question answering.

### Frontend

- `Dashboard.jsx` renders the book library in a card grid.
- `QA.jsx` provides the question input and answer display.
- `BookCard.jsx` and `QuestionBox.jsx` keep the UI modular.
- `api.js` centralizes HTTP calls.

## Optimization Features

- Embedding cache persisted in `backend/data/books.index` and `backend/data/books_metadata.json`
- Smart chunking with overlap to preserve context
- FAISS vector search for fast similarity lookup
- Rebuild avoidance through sync logic that only refreshes when the indexed book set changes

## Notes

- Open Library does not expose the same metadata shape as Goodreads, so proxy ratings and review counts are derived from available popularity fields.
- If `OPENAI_API_KEY` is not set, the RAG pipeline falls back to a grounded local summary of the top retrieved chunk.
- For production use, you would normally add background jobs, stronger validation, better caching invalidation, and source-specific parsers.
