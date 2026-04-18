from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.views import APIView

from .ai_engine import build_recommendation_text, enrich_book, recommend_books
from .models import Book
from .rag_pipeline import BookRAGPipeline
from .scraper import scrape_books
from .serializers import BookSerializer


rag_pipeline = BookRAGPipeline()


class BookListView(APIView):
    def get(self, request):
        if request.query_params.get("scrape") == "true" and not Book.objects.exists():
            scrape_books(query=request.query_params.get("query", "fiction"))

        books = Book.objects.all()
        serializer = BookSerializer(books, many=True)
        return Response(serializer.data)


class BookDetailView(APIView):
    def get(self, request, pk):
        try:
            book = Book.objects.get(pk=pk)
        except Book.DoesNotExist:
            return Response({"detail": "Book not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = BookSerializer(book)
        return Response(serializer.data)


class UploadBookView(APIView):
    def post(self, request):
        data = request.data.copy()
        serializer = BookSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        book = serializer.save()
        enrich_book(book)
        rag_pipeline.rebuild_index()
        return Response(BookSerializer(book).data, status=status.HTTP_201_CREATED)


class AskQuestionView(APIView):
    def post(self, request):
        question = request.data.get("question", "").strip()
        if not question:
            return Response(
                {"detail": "A question is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        response = rag_pipeline.ask(question)
        return Response(response)


@api_view(["GET"])
def recommend_view(request, pk):
    try:
        book = Book.objects.get(pk=pk)
    except Book.DoesNotExist:
        return Response({"detail": "Book not found."}, status=status.HTTP_404_NOT_FOUND)

    recommendations = recommend_books(book)
    serializer = BookSerializer(recommendations, many=True)
    return Response(
        {
            "message": build_recommendation_text(book),
            "book": book.title,
            "recommendations": serializer.data,
        }
    )


@api_view(["POST"])
def scrape_books_view(request):
    query = request.data.get("query", "fiction")
    limit = int(request.data.get("limit", 10))
    books = scrape_books(query=query, limit=limit)
    rag_pipeline.rebuild_index()
    return Response(BookSerializer(books, many=True).data, status=status.HTTP_201_CREATED)
