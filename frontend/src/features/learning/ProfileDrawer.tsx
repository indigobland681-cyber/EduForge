import type { LearningProfile } from "../../types";

interface ProfileDrawerProps {
  profile: LearningProfile;
}

export function ProfileDrawer({ profile }: ProfileDrawerProps) {
  return (
    <aside className="right-panel" aria-label="学习画像详情">
      <section className="panel-section">
        <h2>学习画像</h2>
        <dl className="profile-grid">
          <div><dt>学科</dt><dd>{profile.current_subject}</dd></div>
          <div><dt>知识点</dt><dd>{profile.current_knowledge_point}</dd></div>
          <div><dt>阶段</dt><dd>{profile.stage}</dd></div>
          <div><dt>基础</dt><dd>{profile.level}</dd></div>
          <div><dt>讲解偏好</dt><dd>{profile.explanation_preference}</dd></div>
        </dl>
      </section>
      <section className="panel-section">
        <h2>薄弱点</h2>
        <div className="chip-list">
          {profile.weak_points.map((item) => <span className="chip warning" key={item}>{item}</span>)}
        </div>
      </section>
      <section className="panel-section">
        <h2>已掌握</h2>
        <div className="chip-list">
          {profile.mastered.map((item) => <span className="chip" key={item}>{item}</span>)}
        </div>
      </section>
      <section className="panel-section">
        <h2>近期记录</h2>
        <ul className="plain-feed">
          {profile.recent_records.map((item) => <li key={item}>{item}</li>)}
        </ul>
      </section>
    </aside>
  );
}
