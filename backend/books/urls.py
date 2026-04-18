from django.urls import path

from .views import (
    AskQuestionView,
    BookDetailView,
    BookListView,
    UploadBookView,
    recommend_view,
    scrape_books_view,
)


urlpatterns = [
    path("books/", BookListView.as_view(), name="book-list"),
    path("books/<int:pk>/", BookDetailView.as_view(), name="book-detail"),
    path("recommend/<int:pk>/", recommend_view, name="recommend-book"),
    path("upload-book/", UploadBookView.as_view(), name="upload-book"),
    path("ask-question/", AskQuestionView.as_view(), name="ask-question"),
    path("scrape-books/", scrape_books_view, name="scrape-books"),
]
