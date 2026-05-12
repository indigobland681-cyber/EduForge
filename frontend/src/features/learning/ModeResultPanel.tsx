import ReactMarkdown from "react-markdown";
import rehypeHighlight from "rehype-highlight";
import { MindMapTree } from "./MindMapTree";
import type { ModeResult } from "../../types";

interface ModeResultPanelProps {
  result: ModeResult;
}

export function ModeResultPanel({ result }: ModeResultPanelProps) {
  return (
    <section className="mode-result" aria-label="模式结果">
      <div className="mode-result-header">
        <span>{result.mode}</span>
        <h2>{result.title}</h2>
      </div>
      {result.content_markdown ? <ReactMarkdown rehypePlugins={[rehypeHighlight]}>{result.content_markdown}</ReactMarkdown> : null}
      {result.mindmap ? <MindMapTree node={result.mindmap} /> : null}
      {result.questions.length ? (
        <div className="question-list">
          {result.questions.map((question) => (
            <article className="question-card" key={question.id}>
              <div className="card-meta">{question.type} · {question.difficulty} · {question.knowledge_point}</div>
              <h3>{question.question}</h3>
              {question.options.length ? <ul>{question.options.map((option) => <li key={option}>{option}</li>)}</ul> : null}
              <details>
                <summary>查看答案解析</summary>
                <p><strong>答案：</strong>{question.answer}</p>
                <p>{question.explanation}</p>
              </details>
            </article>
          ))}
        </div>
      ) : null}
      {result.code ? (
        <div className="code-panel">
          <pre><code>{result.code}</code></pre>
          <p>{result.analysis}</p>
        </div>
      ) : null}
      {result.project ? (
        <div className="project-panel">
          <pre>{JSON.stringify(result.project, null, 2)}</pre>
        </div>
      ) : null}
    </section>
  );
}
