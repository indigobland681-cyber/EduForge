import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { demoResult } from "../../data/demo";
import { AssessmentPanel } from "./AssessmentPanel";

describe("AssessmentPanel", () => {
  it("submits selected answers and shows the feedback report", async () => {
    const user = userEvent.setup();
    render(<AssessmentPanel resources={demoResult.resources} />);

    await user.click(screen.getByLabelText("评估泛化能力"));
    await user.click(screen.getByLabelText("过拟合"));
    await user.click(screen.getByRole("button", { name: "提交测评" }));

    expect(await screen.findByText("得分：2 / 2")).toBeInTheDocument();
    expect(screen.getByText("模型评估")).toBeInTheDocument();
  });
});
