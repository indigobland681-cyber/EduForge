import { useState } from "react";
import ReactMarkdown from "react-markdown";
import type { ResourceBundle } from "../../types";

interface ResourceTabsProps {
  resources: ResourceBundle;
}

type TabKey = "explanation" | "mindmap" | "exercises" | "readings" | "code";

const tabs: Array<{ key: TabKey; label: string }> = [
  { key: "explanation", label: "讲解文档" },
  { key: "mindmap", label: "思维导图" },
  { key: "exercises", label: "练习题" },
  { key: "readings", label: "拓展阅读" },
  { key: "code", label: "代码实验" }
];

export function ResourceTabs({ resources }: ResourceTabsProps) {
  const [active, setActive] = useState<TabKey>("explanation");

  return (
    <section className="resource-area" aria-label="生成资源">
      <div className="tab-list" role="tablist" aria-label="资源类型">
        {tabs.map((tab) => (
          <button
            aria-selected={active === tab.key}
            className="tab-button"
            key={tab.key}
            onClick={() => setActive(tab.key)}
            role="tab"
            type="button"
          >
            {tab.label}
          </button>
        ))}
      </div>
      <div className="resource-panel">
        {active === "explanation" ? <ReactMarkdown>{resources.explanation_markdown}</ReactMarkdown> : null}
        {active === "mindmap" ? <pre>{resources.mindmap_mermaid}</pre> : null}
        {active === "exercises" ? (
          <div className="stack">
            {resources.exercises.map((exercise) => (
              <article className="resource-card" key={exercise.question}>
                <h3>{exercise.question}</h3>
                <p>{exercise.options.join(" / ")}</p>
                <p><strong>答案：</strong>{exercise.answer}</p>
                <p>{exercise.explanation}</p>
              </article>
            ))}
          </div>
        ) : null}
        {active === "readings" ? (
          <div className="stack">
            {resources.readings.map((reading) => (
              <article className="resource-card" key={reading.title}>
                <h3>{reading.title}</h3>
                <p>{reading.source_type}</p>
                <p>{reading.keywords.join("、")}</p>
                <p>{reading.note}</p>
              </article>
            ))}
          </div>
        ) : null}
        {active === "code" ? (
          <article className="resource-card">
            <h3>{resources.code_lab.title}</h3>
            <p>{resources.code_lab.task}</p>
            <pre><code>{resources.code_lab.starter_code}</code></pre>
            <p>{resources.code_lab.expected_observation}</p>
          </article>
        ) : null}
      </div>
    </section>
  );
}
