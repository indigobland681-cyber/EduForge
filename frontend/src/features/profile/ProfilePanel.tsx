import type { StudentProfile } from "../../types";

export function ProfilePanel({ profile }: { profile: StudentProfile }) {
  return (
    <section className="section">
      <h2>学生画像</h2>
      <div className="tag-list">
        <span className="tag">知识基础：{profile.knowledge_level}</span>
        <span className="tag">学习目标：{profile.goals.join("、") || "待补充"}</span>
        <span className="tag">薄弱点：{profile.weak_points.join("、") || "待补充"}</span>
        <span className="tag">认知风格：{profile.cognitive_style}</span>
        <span className="tag">练习偏好：{profile.practice_preference}</span>
        <span className="tag">时间约束：每周 {profile.time_budget.hours_per_week ?? "待补充"} 小时</span>
      </div>
    </section>
  );
}
