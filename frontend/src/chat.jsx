import { useState } from "react";

export default function Chat() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [sources, setSources] = useState([]);
  const [loading, setLoading] = useState(false);

  async function ask() {
    if (!question.trim()) return;

    setLoading(true);
    setAnswer("");
    setSources([]);

    try {
      const res = await fetch((import.meta.env.VITE_API_URL || "http://127.0.0.1:8000") + "/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });

      if (!res.ok) throw new Error("Request failed");

      const data = await res.json();
      setAnswer(data.answer);
      setSources(data.sources || []);
    } catch {
      setAnswer("An error occurred. Please check the backend server.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="card">
      <h2>CampusCycle Assistant</h2>

      <input
        placeholder="Ask a question..."
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
      />

      <button onClick={ask} disabled={loading}>
        {loading ? "Thinking..." : "Ask"}
      </button>

      <p>{answer}</p>

      {sources.map((source, i) => (
        <p key={i}>
          <strong>{source.title}</strong> — {source.snippet}
        </p>
      ))}
    </div>
  );
}
