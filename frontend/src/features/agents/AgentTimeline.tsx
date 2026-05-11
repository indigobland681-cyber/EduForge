import { CheckCircle2, CircleAlert, CircleDashed, LoaderCircle } from "lucide-react";
import type { AgentStep } from "../../types";

interface AgentTimelineProps {
  steps: AgentStep[];
}

export function AgentTimeline({ steps }: AgentTimelineProps) {
  return (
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
  );
}
