import { useState } from "react";

export default function QuestionBox({ onSubmit, loading }) {
  const [question, setQuestion] = useState("");

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!question.trim()) return;
    await onSubmit(question);
  };

  return (
    <form onSubmit={handleSubmit} className="rounded-3xl bg-white p-6 shadow-md ring-1 ring-slate-200/70">
      <label htmlFor="question" className="mb-3 block text-sm font-semibold text-slate-700">
        Ask a question across your indexed books
      </label>
      <textarea
        id="question"
        rows="4"
        value={question}
        onChange={(event) => setQuestion(event.target.value)}
        placeholder="What themes show up in these books?"
        className="w-full rounded-2xl border border-slate-300 px-4 py-3 text-sm outline-none transition focus:border-accent focus:ring-2 focus:ring-teal-200"
      />
      <div className="mt-4 flex items-center justify-between">
        <p className="text-xs text-slate-500">RAG uses FAISS search over chunked book descriptions.</p>
        <button
          type="submit"
          disabled={loading}
          className="rounded-full bg-ink px-5 py-2 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:bg-slate-400"
        >
          {loading ? "Thinking..." : "Ask Question"}
        </button>
      </div>
    </form>
  );
}
