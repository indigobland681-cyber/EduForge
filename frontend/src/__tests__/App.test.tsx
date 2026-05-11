import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import App from "../App";

describe("App", () => {
  it("renders the AI introduction workspace", () => {
    render(<App />);

    expect(screen.getByText("人工智能导论")).toBeInTheDocument();
    expect(screen.getByText("多智能体运行")).toBeInTheDocument();
  });
});
