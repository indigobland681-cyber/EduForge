import type { LearningPath } from "../../types";

export function LearningPathPanel({ path }: { path: LearningPath }) {
  return (
    <section className="section">
      <h2>学习路径</h2>
      <ol className="path-list">
        {path.nodes.map((node) => (
          <li key={node.topic}>
            <strong>{node.topic}</strong>
            <span>{node.duration_minutes} 分钟</span>
            <p>{node.practice}</p>
            <p>{node.mastery_standard}</p>
          </li>
        ))}
      </ol>
    </section>
  );
}
