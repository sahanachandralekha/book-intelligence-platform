export default function BookCard({ book }) {
  return (
    <article className="rounded-xl bg-white p-4 shadow-md ring-1 ring-slate-200/70">
      <div className="mb-3 flex items-start justify-between gap-4">
        <div>
          <h3 className="font-display text-2xl leading-tight">{book.title}</h3>
          <p className="text-sm text-slate-600">{book.author || "Unknown author"}</p>
        </div>
        <span className="rounded-full bg-amber-100 px-3 py-1 text-xs font-semibold text-amber-800">
          {book.rating || 0} / 5
        </span>
      </div>

      <div className="space-y-3 text-sm text-slate-700">
        <p>{book.description || "No description available."}</p>
        <p>
          <span className="font-semibold text-ink">Summary:</span> {book.summary || "Pending summary."}
        </p>
        <div className="flex flex-wrap gap-2">
          <span className="rounded-full bg-teal-100 px-3 py-1 text-xs font-semibold text-teal-800">
            {book.genre || "General"}
          </span>
          <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-700">
            {book.sentiment || "Neutral"}
          </span>
          <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-700">
            {book.review_count || 0} reviews
          </span>
        </div>
        <a
          href={book.book_url}
          target="_blank"
          rel="noreferrer"
          className="inline-flex text-sm font-semibold text-accent hover:text-teal-900"
        >
          View Book
        </a>
      </div>
    </article>
  );
}
