import "./styles/global.css";

export default function App() {
  return (
    <main className="app-shell">
      <aside className="sidebar" aria-label="学生画像">
        <section className="section">
          <h2>学生画像</h2>
          <div className="tag-list">
            <span className="tag">知识基础：入门</span>
            <span className="tag">薄弱点：概率基础</span>
            <span className="tag">时间约束：每周 6 小时</span>
          </div>
        </section>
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
          <button type="button">生成资源</button>
        </header>

        <section className="section" aria-labelledby="agent-heading">
          <h2 id="agent-heading">多智能体运行</h2>
          <p className="subtitle">画像、课程理解、资源生成、路径规划、评估反馈和安全校验正在形成学习闭环。</p>
        </section>
      </section>

      <aside className="aside" aria-label="学习路径">
        <section className="section">
          <h2>学习路径</h2>
          <p className="subtitle">概率基础快速补齐 → 机器学习基础 → 代码实验复盘</p>
        </section>
      </aside>
    </main>
  );
}
