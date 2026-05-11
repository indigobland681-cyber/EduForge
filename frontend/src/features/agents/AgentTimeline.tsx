import { CheckCircle2, CircleAlert, CircleDashed, LoaderCircle } from "lucide-react";
import type { AgentStep } from "../../types";

interface AgentTimelineProps {
  steps: AgentStep[];
}

export function AgentTimeline({ steps }: AgentTimelineProps) {
  const completedCount = steps.filter((step) => step.status === "completed").length;
  const totalCount = steps.length;
  const percent = totalCount ? (completedCount / totalCount) * 100 : 0;

  return (
    <div className="agent-progress-group">
      <div className="progress-header">
        <span>生成进度</span>
        <span>
          {completedCount} / {totalCount}
        </span>
      </div>
      <div
        aria-label="智能体生成进度"
        aria-valuemax={totalCount}
        aria-valuemin={0}
        aria-valuenow={completedCount}
        className="agent-progress"
        role="progressbar"
      >
        <span style={{ width: `${percent}%` }} />
      </div>
      <ol className="agent-timeline" aria-label="多智能体运行步骤">
        {steps.map((step) => (
          <li className="agent-step" data-status={step.status} key={step.agent}>
            <span className="agent-marker" aria-hidden="true">
              {step.status === "completed" ? <CheckCircle2 size={18} /> : null}
              {step.status === "running" ? <LoaderCircle size={18} /> : null}
              {step.status === "needs_review" || step.status === "failed" ? <CircleAlert size={18} /> : null}
              {step.status === "pending" ? <CircleDashed size={18} /> : null}
            </span>
            <span>
              <strong>{step.agent}</strong>
              <span className="agent-summary">{step.summary}</span>
              {step.output_summary ? <span className="agent-output">{step.output_summary}</span> : null}
            </span>
          </li>
        ))}
      </ol>
    </div>
  );
}
