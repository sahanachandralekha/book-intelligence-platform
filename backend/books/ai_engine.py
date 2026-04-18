from collections import Counter
from typing import Iterable, Optional

from .models import Book


GENRE_KEYWORDS = {
    "Fantasy": ["magic", "dragon", "kingdom", "sorcer", "quest", "myth"],
    "Romance": ["love", "romance", "heart", "relationship", "marriage"],
    "Thriller": ["murder", "crime", "investigation", "killer", "suspense"],
    "Sci-Fi": ["space", "future", "robot", "alien", "science fiction", "galaxy"],
    "Mystery": ["mystery", "detective", "clue", "disappearance", "case"],
    "Historical": ["war", "empire", "century", "historical", "period"],
    "Young Adult": ["teen", "school", "coming of age", "young adult"],
}

POSITIVE_WORDS = {"hope", "love", "joy", "wonder", "friendship", "uplifting", "inspiring"}
NEGATIVE_WORDS = {"dark", "betrayal", "war", "grief", "loss", "danger", "revenge"}


def generate_summary(description: str, max_sentences: int = 2) -> str:
    if not description:
        return "No description is available for this book yet."

    sentences = [part.strip() for part in description.replace("\n", " ").split(".") if part.strip()]
    if not sentences:
        return description[:240].strip()
    return ". ".join(sentences[:max_sentences]).strip() + "."


def classify_genre(text: str) -> str:
    lowered = (text or "").lower()
    best_genre = "General"
    best_score = 0

    for genre, keywords in GENRE_KEYWORDS.items():
        score = sum(1 for keyword in keywords if keyword in lowered)
        if score > best_score:
            best_genre = genre
            best_score = score

    return best_genre


def analyze_sentiment(text: str) -> str:
    lowered_words = lowered_tokens(text)
    positive = sum(1 for token in lowered_words if token in POSITIVE_WORDS)
    negative = sum(1 for token in lowered_words if token in NEGATIVE_WORDS)

    if positive > negative:
        return "Positive"
    if negative > positive:
        return "Dark"
    return "Neutral"


def lowered_tokens(text: str) -> Iterable[str]:
    return [token.strip(" ,.!?;:()[]{}\"'").lower() for token in (text or "").split()]


def enrich_book(book: Book) -> Book:
    book.summary = generate_summary(book.description)
    book.genre = classify_genre(f"{book.title} {book.description}")
    book.sentiment = analyze_sentiment(book.description)
    book.save(update_fields=["summary", "genre", "sentiment"])
    return book


def recommend_books(book: Book, limit: int = 3):
    candidates = Book.objects.exclude(pk=book.pk)
    if book.genre:
        matches = list(candidates.filter(genre=book.genre)[:limit])
        if matches:
            return matches
    return list(candidates.order_by("-rating", "-review_count")[:limit])


def build_recommendation_text(book: Book) -> str:
    recommendations = recommend_books(book, limit=1)
    if not recommendations:
        return f"No related books are available yet for {book.title}."

    recommendation = recommendations[0]
    return f"If you like {book.title}, you may also like {recommendation.title}."
