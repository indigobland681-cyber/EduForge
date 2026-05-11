import type { ResourceBundle } from "../../types";

export function AssessmentPanel({ resources }: { resources: ResourceBundle }) {
  return (
    <section className="section">
      <h2>学习测评</h2>
      {resources.exercises.slice(0, 2).map((exercise) => (
        <article className="compact-card" key={exercise.question}>
          <strong>{exercise.knowledge_point}</strong>
          <p>{exercise.question}</p>
          <p>解析入口：{exercise.explanation}</p>
        </article>
      ))}
    </section>
  );
}
