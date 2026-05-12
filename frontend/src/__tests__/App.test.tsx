import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import App from "../App";
import { getConversation, streamChat } from "../api/client";
import type { ChatResponse, StudyMode } from "../types";

const profile = {
  user_id: "demo-user",
  current_subject: "数据结构",
  current_knowledge_point: "链表",
  learning_goals: ["复习"],
  level: "入门",
  weak_points: [],
  common_mistakes: [],
  mastered: [],
  stage: "复习",
  explanation_preference: "示例讲解",
  recent_records: [],
  interests: []
};

const apiMocks = vi.hoisted(() => ({
  getConversation: vi.fn(() =>
    Promise.resolve({
      id: "conv-linked-list",
      messages: [
        { role: "user", content: "讲讲链表" },
        { role: "assistant", content: "链表由节点和指针组成。" }
      ]
    })
  ),
  listConversations: vi.fn(() =>
    Promise.resolve([
      {
        id: "conv-linked-list",
        title: "链表复习与边界条件",
        subject: "数据结构",
        mode: "course_doc",
        updated_at: "2026-05-12"
      },
      {
        id: "conv-sort",
        title: "快速排序复杂度",
        subject: "数据结构",
        mode: "course_doc",
        updated_at: "2026-05-12"
      }
    ])
  ),
  streamChat: vi.fn(
    async (
      _message: string,
      _mode: StudyMode,
      _onChunk: (chunk: string) => void,
      _conversationId?: string
    ): Promise<ChatResponse> =>
      Promise.resolve({
        conversation_id: "conv-new",
        message: { role: "assistant", content: "收到，继续讲解。" },
        profile,
        recommendations: [],
        mode_result: { mode: "course_doc", title: "", content_markdown: "", questions: [], code: "", analysis: "" },
        safety: { passed: true, risk_level: "low", notes: [] }
      })
  )
}));

vi.mock("../api/client", () => apiMocks);

describe("App", () => {
  beforeEach(() => {
    apiMocks.getConversation.mockClear();
    apiMocks.streamChat.mockClear();
    apiMocks.listConversations.mockClear();
  });

  it("renders the chat workspace without the right profile module", () => {
    render(<App />);

    expect(screen.getByText("EduForge")).toBeInTheDocument();
    expect(screen.getByText("数据结构学习系统")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /课程讲解/ })).toBeInTheDocument();
    expect(screen.queryByLabelText("学习画像详情")).not.toBeInTheDocument();
    expect(screen.queryByText("猜你想问")).not.toBeInTheDocument();
  });

  it("sends with Enter and keeps Shift Enter for multiline input", async () => {
    render(<App />);
    const input = screen.getByLabelText("输入学习问题");

    fireEvent.change(input, { target: { value: "请讲栈的应用" } });
    fireEvent.keyDown(input, { key: "Enter", code: "Enter", shiftKey: true });
    expect(streamChat).not.toHaveBeenCalled();

    fireEvent.keyDown(input, { key: "Enter", code: "Enter" });

    await waitFor(() => {
      expect(streamChat).toHaveBeenCalledWith("请讲栈的应用", "course_doc", expect.any(Function), undefined);
    });
  });

  it("clears the current thread when starting a new chat", async () => {
    render(<App />);
    expect(await screen.findByText(/链表学习引导/)).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "新聊天" }));

    expect(screen.queryByText(/链表学习引导/)).not.toBeInTheDocument();
    expect(screen.getByLabelText("输入学习问题")).toHaveValue("");
  });

  it("loads stored messages when a history item is clicked", async () => {
    render(<App />);
    const history = await screen.findByRole("button", { name: /链表复习与边界条件/ });

    fireEvent.click(history);

    await waitFor(() => {
      expect(getConversation).toHaveBeenCalledWith("conv-linked-list");
    });
    expect(await screen.findByText("讲讲链表")).toBeInTheDocument();
    expect(screen.getByText("链表由节点和指针组成。")).toBeInTheDocument();
  });

  it("filters stored conversations from search chat", async () => {
    render(<App />);
    await screen.findByText("链表复习与边界条件");

    fireEvent.click(screen.getByRole("button", { name: "搜索聊天" }));
    fireEvent.change(screen.getByPlaceholderText("搜索历史会话"), { target: { value: "排序" } });

    const historyList = screen.getByLabelText("历史会话列表");
    expect(within(historyList).queryByText("链表复习与边界条件")).not.toBeInTheDocument();
    expect(within(historyList).getByText("快速排序复杂度")).toBeInTheDocument();
  });

  it("keeps the latest streaming output in view", async () => {
    const scrollIntoView = vi.fn();
    Element.prototype.scrollIntoView = scrollIntoView;
    let finishStreaming: (() => void) | undefined;
    apiMocks.streamChat.mockImplementationOnce(async (_message, _mode, onChunk) => {
      onChunk("正在生成第一段");
      await new Promise<void>((resolve) => {
        finishStreaming = resolve;
      });
      onChunk("继续生成第二段");
      return {
        conversation_id: "conv-new",
        message: { role: "assistant", content: "正在生成第一段继续生成第二段" },
        profile,
        recommendations: [],
        mode_result: { mode: "course_doc", title: "", content_markdown: "", questions: [], code: "", analysis: "" },
        safety: { passed: true, risk_level: "low", notes: [] }
      };
    });

    render(<App />);
    const input = screen.getByLabelText("输入学习问题");
    fireEvent.change(input, { target: { value: "继续讲链表" } });
    fireEvent.keyDown(input, { key: "Enter", code: "Enter" });

    expect(input).toHaveValue("");
    expect(await screen.findByText(/正在生成第一段/)).toBeInTheDocument();
    await waitFor(() => {
      expect(scrollIntoView).toHaveBeenCalled();
    });
    finishStreaming?.();
  });
});
