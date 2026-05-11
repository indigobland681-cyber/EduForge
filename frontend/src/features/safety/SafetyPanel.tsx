import type { SafetyReview } from "../../types";

export function SafetyPanel({ safety }: { safety: SafetyReview }) {
  return (
    <section className="section">
      <h2>安全校验</h2>
      <p className="status-line">状态：{safety.status === "passed" ? "已通过" : "需确认"}</p>
      <ul className="plain-list">
        {safety.notes.map((note) => (
          <li key={note}>{note}</li>
        ))}
      </ul>
    </section>
  );
}
