import { useState } from "react";
import { submitAssessment } from "../../api/client";
import type { AssessmentReport, ResourceBundle } from "../../types";

export function AssessmentPanel({ resources }: { resources: ResourceBundle }) {
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [report, setReport] = useState<AssessmentReport | null>(null);
  const [loading, setLoading] = useState(false);
  const exercises = resources.exercises.slice(0, 2);

  async function handleSubmit() {
    setLoading(true);
    const nextReport = await submitAssessment(
      exercises.map((exercise) => ({
        question_id: exercise.knowledge_point,
        answer: answers[exercise.knowledge_point] ?? ""
      }))
    );
    setReport(nextReport);
    setLoading(false);
  }

  return (
    <section className="section">
      <h2>学习测评</h2>
      {exercises.map((exercise) => (
        <article className="compact-card" key={exercise.question}>
          <strong>{exercise.knowledge_point}</strong>
          <p>{exercise.question}</p>
          <div className="option-list">
            {exercise.options.map((option) => (
              <label className="option-item" key={option}>
                <input
                  checked={answers[exercise.knowledge_point] === option}
                  name={exercise.knowledge_point}
                  onChange={() =>
                    setAnswers((current) => ({
                      ...current,
                      [exercise.knowledge_point]: option
                    }))
                  }
                  type="radio"
                />
                {option}
              </label>
            ))}
          </div>
          <p>解析入口：{exercise.explanation}</p>
        </article>
      ))}
      <button disabled={loading} onClick={() => void handleSubmit()} type="button">
        {loading ? "提交中" : "提交测评"}
      </button>
      {report ? (
        <article className="compact-card assessment-report" aria-live="polite">
          <h3>测评反馈</h3>
          <p>得分：{report.score} / {report.total}</p>
          <p>薄弱点更新：{report.updated_weak_points.join("、")}</p>
          <p>{report.feedback}</p>
        </article>
      ) : null}
    </section>
  );
}
