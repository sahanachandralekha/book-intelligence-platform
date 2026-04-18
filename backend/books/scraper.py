from dataclasses import dataclass
from typing import List

import requests
from bs4 import BeautifulSoup

from .ai_engine import enrich_book
from .models import Book


OPEN_LIBRARY_SEARCH_URL = "https://openlibrary.org/search.json"


@dataclass
class ScrapedBook:
    title: str
    author: str
    description: str
    rating: float
    review_count: int
    book_url: str


def scrape_books(query: str = "fiction", limit: int = 10) -> List[Book]:
    """
    Uses Open Library search results to bootstrap a set of books.
    Open Library does not expose Goodreads-style ratings directly, so we create
    deterministic proxy values from available popularity metrics to keep the
    demo application functional with a public source.
    """
    response = requests.get(
        OPEN_LIBRARY_SEARCH_URL,
        params={"q": query, "limit": limit},
        timeout=30,
        headers={"User-Agent": "BookIntelligencePlatform/1.0"},
    )
    response.raise_for_status()

    payload = response.json()
    created_books = []

    for item in payload.get("docs", []):
        title = item.get("title") or "Untitled"
        author = ", ".join(item.get("author_name", [])[:2]) or "Unknown"
        description = build_description_from_search_result(item)
        edition_count = item.get("edition_count") or 0
        rating = min(5.0, round(3 + (edition_count / 10), 1))
        review_count = (item.get("want_to_read_count") or 0) + (item.get("already_read_count") or 0)
        key = item.get("key", "")
        book_url = f"https://openlibrary.org{key}" if key else f"https://openlibrary.org/search?q={title}"

        book, _ = Book.objects.update_or_create(
            book_url=book_url,
            defaults={
                "title": title,
                "author": author,
                "description": description,
                "rating": rating,
                "review_count": review_count,
            },
        )
        enrich_book(book)
        created_books.append(book)

    return created_books


def build_description_from_search_result(item: dict) -> str:
    subjects = item.get("subject", [])[:6]
    first_sentence = item.get("first_sentence")
    if isinstance(first_sentence, list):
        first_sentence = first_sentence[0] if first_sentence else ""

    html = f"<div><p>{first_sentence or ''}</p><p>{', '.join(subjects)}</p></div>"
    soup = BeautifulSoup(html, "html.parser")
    text = " ".join(part.strip() for part in soup.stripped_strings)
    return text or f"{item.get('title', 'This book')} is cataloged on Open Library."
