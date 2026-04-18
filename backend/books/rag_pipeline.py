import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
from django.conf import settings

from .models import Book

try:
    from langchain_core.prompts import PromptTemplate
except ImportError:  # pragma: no cover
    from langchain.prompts import PromptTemplate

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover
    OpenAI = None


class BookRAGPipeline:
    def __init__(self):
        self.model: Optional[Any] = None
        self.faiss: Optional[Any] = None
        self.index_path = Path(settings.AI_DATA_DIR) / "books.index"
        self.metadata_path = Path(settings.AI_DATA_DIR) / "books_metadata.json"
        self.index = None
        self.metadata: List[Dict] = []

    def _get_model(self):
        if self.model is None:
            from sentence_transformers import SentenceTransformer

            self.model = SentenceTransformer(settings.EMBEDDING_MODEL_NAME)
        return self.model

    def _get_faiss(self):
        if self.faiss is None:
            import faiss

            self.faiss = faiss
        return self.faiss

    def chunk_text(self, text: str, chunk_size: int = 280, overlap: int = 50) -> List[str]:
        words = text.split()
        if not words:
            return []

        chunks = []
        step = max(1, chunk_size - overlap)
        for start in range(0, len(words), step):
            chunk_words = words[start : start + chunk_size]
            if not chunk_words:
                continue
            chunks.append(" ".join(chunk_words))
            if start + chunk_size >= len(words):
                break
        return chunks

    def _load_existing_state(self):
        if self.index_path.exists():
            self.index = self._get_faiss().read_index(str(self.index_path))
        if self.metadata_path.exists():
            self.metadata = json.loads(self.metadata_path.read_text(encoding="utf-8"))

    def _save_state(self):
        if self.index is not None:
            self._get_faiss().write_index(self.index, str(self.index_path))
        self.metadata_path.write_text(json.dumps(self.metadata, indent=2), encoding="utf-8")

    def _book_signature(self, book: Book) -> str:
        return f"{book.id}:{book.title}:{book.author}:{book.description}:{book.summary}"

    def rebuild_index(self):
        self.metadata = []
        embeddings = []

        for book in Book.objects.all().order_by("id"):
            chunks = self.chunk_text(book.description or book.summary or book.title)
            if not chunks:
                continue
            for chunk in chunks:
                self.metadata.append(
                    {
                        "book_id": book.id,
                        "book_title": book.title,
                        "chunk": chunk,
                        "signature": self._book_signature(book),
                    }
                )
            embeddings.extend(self._get_model().encode(chunks, convert_to_numpy=True))

        if embeddings:
            embedding_matrix = np.asarray(embeddings, dtype="float32")
            dimension = embedding_matrix.shape[1]
            self.index = self._get_faiss().IndexFlatL2(dimension)
            self.index.add(embedding_matrix)
        else:
            self.index = self._get_faiss().IndexFlatL2(self._get_model().get_sentence_embedding_dimension())

        self._save_state()

    def sync_index(self):
        self._load_existing_state()
        current_books = list(Book.objects.all())
        current_signatures = {book.id: self._book_signature(book) for book in current_books}
        cached_signatures = {}
        for item in self.metadata:
            cached_signatures[item["book_id"]] = item.get("signature", "")

        if current_signatures != cached_signatures:
            self.rebuild_index()

    def ask(self, question: str, top_k: int = 3) -> Dict:
        self.sync_index()

        if self.index is None or self.index.ntotal == 0:
            return {
                "answer": "No indexed books are available yet. Add or scrape books first.",
                "sources": [],
            }

        query_embedding = self._get_model().encode([question], convert_to_numpy=True).astype("float32")
        distances, indices = self.index.search(query_embedding, top_k)

        retrieved = []
        for idx in indices[0]:
            if idx == -1 or idx >= len(self.metadata):
                continue
            retrieved.append(self.metadata[idx])

        if not retrieved:
            return {"answer": "I could not find relevant book content.", "sources": []}

        context = "\n\n".join(
            f"Book: {item['book_title']}\nContext: {item['chunk']}" for item in retrieved
        )
        answer = self._generate_answer(question, context, retrieved)
        sources = list(dict.fromkeys(item["book_title"] for item in retrieved))
        return {"answer": answer, "sources": sources}

    def _generate_answer(self, question: str, context: str, retrieved: List[Dict]) -> str:
        prompt = PromptTemplate.from_template(
            "Question: {question}\n\nUse only this book context:\n{context}\n\nAnswer:"
        )
        rendered_prompt = prompt.format(question=question, context=context)

        if settings.OPENAI_API_KEY and OpenAI is not None:
            client = OpenAI(api_key=settings.OPENAI_API_KEY)
            completion = client.responses.create(
                model="gpt-4.1-mini",
                input=[
                    {
                        "role": "system",
                        "content": "Answer questions using only the supplied book context. Mention uncertainty if context is limited.",
                    },
                    {
                        "role": "user",
                        "content": rendered_prompt,
                    },
                ],
            )
            return completion.output_text.strip()

        first = retrieved[0]
        return (
            f"Based on {first['book_title']}, the available context suggests: "
            f"{first['chunk'][:320].strip()}"
        )
