import "./styles/global.css";
import { useState } from "react";
import { generateResources } from "./api/client";
import { demoResult } from "./data/demo";
import { AgentTimeline } from "./features/agents/AgentTimeline";
import { AssessmentPanel } from "./features/assessment/AssessmentPanel";
import { ProfileChat } from "./features/chat/ProfileChat";
import { LearningPathPanel } from "./features/path/LearningPathPanel";
import { ProfilePanel } from "./features/profile/ProfilePanel";
import { ResourceTabs } from "./features/resources/ResourceTabs";
import { SafetyPanel } from "./features/safety/SafetyPanel";
import type { GenerateResponse } from "./types";

export default function App() {
  const [result, setResult] = useState<GenerateResponse>(demoResult);
  const [loading, setLoading] = useState(false);

  async function handleGenerate(message: string) {
    setLoading(true);
    const next = await generateResources(message);
    setResult(next);
    setLoading(false);
  }

  return (
    <main className="app-shell">
      <aside className="sidebar" aria-label="学生画像">
        <ProfilePanel profile={result.profile} />
        <section className="section">
          <h2>课程章节</h2>
          <p className="subtitle">机器学习基础、状态空间搜索、知识表示与推理。</p>
        </section>
      </aside>

      <section className="workspace">
        <header className="workspace-header">
          <div>
            <h1 className="workspace-title">人工智能导论</h1>
            <p className="subtitle">个性化学习资源生成与多智能体辅导工作台</p>
          </div>
          <button disabled={loading} onClick={() => void handleGenerate("我想复习机器学习，概率基础比较弱。")} type="button">
            {loading ? "生成中" : "生成资源"}
          </button>
        </header>

        <section className="section">
          <ProfileChat loading={loading} onGenerate={handleGenerate} />
        </section>
        <section className="section" aria-labelledby="agent-heading">
          <h2 id="agent-heading">多智能体运行</h2>
          <AgentTimeline steps={result.run.steps} />
        </section>
        <ResourceTabs resources={result.resources} />
        <AssessmentPanel resources={result.resources} />
        <SafetyPanel safety={result.safety} />
      </section>

      <aside className="aside" aria-label="学习路径">
        <LearningPathPanel path={result.learning_path} />
        <section className="section">
          <h2>当前主题</h2>
          <p className="subtitle">{result.resources.topic}</p>
        </section>
      </aside>
    </main>
  );
}
