import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { ResourceTabs } from "./ResourceTabs";
import { demoResult } from "../../data/demo";

describe("ResourceTabs", () => {
  it("renders the five resource categories", () => {
    render(<ResourceTabs resources={demoResult.resources} />);

    expect(screen.getByRole("tab", { name: "讲解文档" })).toBeInTheDocument();
    expect(screen.getByRole("tab", { name: "思维导图" })).toBeInTheDocument();
    expect(screen.getByRole("tab", { name: "练习题" })).toBeInTheDocument();
    expect(screen.getByRole("tab", { name: "拓展阅读" })).toBeInTheDocument();
    expect(screen.getByRole("tab", { name: "代码实验" })).toBeInTheDocument();
  });
});
