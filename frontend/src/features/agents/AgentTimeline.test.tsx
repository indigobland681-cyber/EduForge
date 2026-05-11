import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { AgentTimeline } from "./AgentTimeline";

describe("AgentTimeline", () => {
  it("shows all agent steps", () => {
    render(
      <AgentTimeline
        steps={[
          { agent: "画像智能体", status: "completed", summary: "识别学习画像" },
          { agent: "安全校验智能体", status: "completed", summary: "检查生成内容" }
        ]}
      />
    );

    expect(screen.getByText("画像智能体")).toBeInTheDocument();
    expect(screen.getByText("安全校验智能体")).toBeInTheDocument();
    expect(screen.getByRole("progressbar", { name: "智能体生成进度" })).toHaveAttribute(
      "aria-valuenow",
      "2"
    );
  });
});
