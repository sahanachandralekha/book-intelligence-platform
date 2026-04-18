import { useState } from "react";
import QuestionBox from "../components/QuestionBox";
import { askQuestion } from "../api";

export default function QA() {
  const [response, setResponse] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleAsk = async (question) => {
    setLoading(true);
    setError("");

    try {
      const data = await askQuestion(question);
      setResponse({ question, ...data });
    } catch (err) {
      setError("Question answering failed. Check that the backend is running and books are indexed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="grid gap-6 lg:grid-cols-[1.1fr_0.9fr]">
      <QuestionBox onSubmit={handleAsk} loading={loading} />

      <div className="rounded-3xl bg-white p-6 shadow-md ring-1 ring-slate-200/70">
        <p className="text-sm font-semibold uppercase tracking-[0.2em] text-accent">Answer Panel</p>
        {error ? <p className="mt-4 rounded-2xl bg-red-50 px-4 py-3 text-sm text-red-700">{error}</p> : null}

        {response ? (
          <div className="mt-4 space-y-4">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Question</p>
              <p className="mt-1 text-slate-800">{response.question}</p>
            </div>
            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Answer</p>
              <p className="mt-1 text-slate-800">{response.answer}</p>
            </div>
            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Source Book</p>
              <p className="mt-1 text-slate-800">{response.sources?.join(", ") || "No source returned"}</p>
            </div>
          </div>
        ) : (
          <p className="mt-4 text-slate-600">Submit a question to retrieve relevant chunks and generate an answer.</p>
        )}
      </div>
    </section>
  );
}
