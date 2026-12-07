import { useState } from "react";
import api from "../api/client";
import { Heading, Feedback, Result } from "../components/UI";
import { useRequest } from "../hooks/useRequest";

export default function Assistant() {
  const req = useRequest();
  const [question, setQuestion] = useState("");
  const [history, setHistory] = useState(false);
  const [confidence, setConfidence] = useState(0);
  const [date, setDate] = useState("");

  function ask(e) {
    e.preventDefault();

    req.run(() => api.post("/assistant/ask", {
      question,
      include_history: history,
      min_confidence: Number(confidence),
      ...(date ? { as_of: new Date(date).toISOString() } : {})
    }));
  }

  return (
    <>
      <Heading title="MemoryMesh AI Assistant"
        subtitle="Ask questions grounded in verified stored knowledge." />

      <section className="panel assistant-panel">
        <h2>What would you like to know?</h2>

        <form onSubmit={ask}>
          <textarea required rows={4}
            placeholder="What is the current Python version of Server A?"
            value={question}
            onChange={e => setQuestion(e.target.value)} />

          <div className="form-grid">
            <label>Minimum Confidence
              <input type="number" min="0" max="1" step="0.1"
                value={confidence}
                onChange={e => setConfidence(e.target.value)} />
            </label>

            <label>As Of (optional)
              <input type="datetime-local" value={date}
                onChange={e => setDate(e.target.value)} />
            </label>
          </div>

          <label className="inline-label">
            <input type="checkbox" checked={history}
              onChange={e => setHistory(e.target.checked)} />
            Include Historical Knowledge
          </label>

          <button disabled={req.loading}>Ask MemoryMesh</button>
        </form>

        <Feedback request={req} />

        {req.data && (
          <article className="answer">
            <h2>AI Response</h2>
            <p className="answer-text">
              {req.data.answer || "No answer returned."}
            </p>

            {req.data.confidence != null && (
              <p>
                Confidence: {(req.data.confidence * 100).toFixed(1)}%
              </p>
            )}

            <h3>Evidence and Citations</h3>
            <Result data={
              req.data.citations ?? req.data.evidence ?? []
            } />

            <details>
              <summary>Complete response details</summary>
              <Result data={req.data} />
            </details>
          </article>
        )}
      </section>
    </>
  );
}
