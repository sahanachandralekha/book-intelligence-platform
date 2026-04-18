import { useEffect, useState } from "react";
import BookCard from "../components/BookCard";
import { fetchBooks, scrapeBooks } from "../api";

export default function Dashboard() {
  const [books, setBooks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [scraping, setScraping] = useState(false);
  const [error, setError] = useState("");

  const loadBooks = async () => {
    setLoading(true);
    try {
      const data = await fetchBooks();
      setBooks(data);
      setError("");
    } catch (err) {
      setError("Unable to load books. Make sure the Django API is running.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadBooks();
  }, []);

  const handleScrape = async () => {
    setScraping(true);
    try {
      await scrapeBooks("fiction", 9);
      await loadBooks();
    } catch (err) {
      setError("Scraping failed. Check the backend logs and network access.");
    } finally {
      setScraping(false);
    }
  };

  return (
    <section className="space-y-6">
      <div className="flex flex-col gap-4 rounded-3xl bg-white/80 p-6 shadow-sm ring-1 ring-slate-200/70 md:flex-row md:items-end md:justify-between">
        <div>
          <p className="text-sm font-semibold uppercase tracking-[0.2em] text-accent">Dashboard</p>
          <h1 className="font-display text-4xl">Book collection with AI enrichment</h1>
          <p className="mt-2 max-w-3xl text-slate-600">
            Browse scraped books, summaries, genres, and sentiment labels. Use the scraper button to seed the library from Open Library.
          </p>
        </div>
        <button
          onClick={handleScrape}
          disabled={scraping}
          className="rounded-full bg-accent px-5 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-teal-700 disabled:cursor-not-allowed disabled:bg-teal-300"
        >
          {scraping ? "Scraping..." : "Scrape Books"}
        </button>
      </div>

      {error ? (
        <div className="rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">{error}</div>
      ) : null}

      {loading ? (
        <div className="rounded-2xl bg-white p-10 text-center text-slate-500 shadow-sm ring-1 ring-slate-200/70">
          Loading books...
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-6 xl:grid-cols-3 md:grid-cols-2">
          {books.map((book) => (
            <BookCard key={book.id} book={book} />
          ))}
        </div>
      )}
    </section>
  );
}
