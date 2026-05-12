import { demoChatResponse } from "../data/learningDemo";
import type {
  AssessmentAnswer,
  AssessmentReport,
  ChatResponse,
  CodeExplainResponse,
  ConversationDetail,
  ConversationSummary,
  GenerateResponse,
  ProjectGenerateResponse,
  QuizQuestion,
  QuizSubmitResult,
  StudyMode
} from "../types";
import { demoResult } from "../data/demo";

const API_BASE = "http://127.0.0.1:8000";

function delay(ms: number) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function emitDemoStream(onChunk: (chunk: string) => void) {
  const content = demoChatResponse.message.content;
  for (let index = 0; index < content.length; index += 18) {
    onChunk(content.slice(index, index + 18));
    await delay(8);
  }
}

async function postJson<T>(path: string, body: unknown, fallback: T): Promise<T> {
  try {
    const response = await fetch(`${API_BASE}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return (await response.json()) as T;
  } catch {
    return fallback;
  }
}

export async function sendChat(message: string, mode: StudyMode, conversationId?: string): Promise<ChatResponse> {
  return postJson<ChatResponse>(
    "/api/chat",
    { user_id: "demo-user", conversation_id: conversationId, subject: "数据结构", mode, message },
    {
      ...demoChatResponse,
      message: { role: "assistant", content: demoChatResponse.message.content },
      mode_result: { ...demoChatResponse.mode_result, mode }
    }
  );
}

export async function listConversations(): Promise<ConversationSummary[]> {
  try {
    const response = await fetch(`${API_BASE}/api/conversations`);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return ((await response.json()) as { items: ConversationSummary[] }).items;
  } catch {
    return [];
  }
}

export async function getConversation(conversationId: string): Promise<ConversationDetail> {
  const response = await fetch(`${API_BASE}/api/conversations/${conversationId}`);
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return (await response.json()) as ConversationDetail;
}

export async function streamChat(
  message: string,
  mode: StudyMode,
  onChunk: (chunk: string) => void,
  conversationId?: string
): Promise<ChatResponse> {
  let finalResponse: ChatResponse | null = null;
  try {
    const response = await fetch(`${API_BASE}/api/chat/stream`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ user_id: "demo-user", conversation_id: conversationId, subject: "数据结构", mode, message })
    });
    if (!response.ok || !response.body) throw new Error(`HTTP ${response.status}`);
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    const consumeEvent = (eventText: string) => {
      const data = eventText
        .split("\n")
        .filter((line) => line.startsWith("data: "))
        .map((line) => line.slice(6))
        .join("\n");
      if (!data || data === "[DONE]") return;
      try {
        const payload = JSON.parse(data) as { type?: string; content?: string; response?: ChatResponse };
        if (payload.type === "chunk" && payload.content) onChunk(payload.content);
        if (payload.type === "final" && payload.response) finalResponse = payload.response;
      } catch {
        onChunk(`${data}\n`);
      }
    };

    while (true) {
      const { done, value } = await reader.read();
      if (done) {
        buffer += decoder.decode();
        break;
      }
      buffer += decoder.decode(value, { stream: true });
      const events = buffer.split("\n\n");
      buffer = events.pop() ?? "";
      for (const eventText of events) {
        consumeEvent(eventText);
      }
    }
    if (buffer) consumeEvent(buffer);
  } catch {
    await emitDemoStream(onChunk);
  }
  return finalResponse ?? sendChat(message, mode, conversationId);
}

export async function generateQuiz(knowledgePoint: string): Promise<QuizQuestion[]> {
  const response = await postJson<{ questions: QuizQuestion[] }>(
    "/api/quiz/generate",
    { user_id: "demo-user", knowledge_point: knowledgePoint, difficulty: "入门", count: 5 },
    { questions: demoChatResponse.mode_result.questions }
  );
  return response.questions;
}

export async function submitQuiz(questionId: string, answer: string): Promise<QuizSubmitResult> {
  return postJson<QuizSubmitResult>(
    "/api/quiz/submit",
    { user_id: "demo-user", question_id: questionId, answer },
    {
      question_id: questionId,
      is_correct: false,
      correct_answer: "参考答案",
      explanation: "后端不可用时显示本地解析。",
      updated_profile: demoChatResponse.profile
    }
  );
}

export async function explainCode(knowledgePoint: string): Promise<CodeExplainResponse> {
  return postJson<CodeExplainResponse>(
    "/api/code/explain",
    { user_id: "demo-user", knowledge_point: knowledgePoint, language: "Python" },
    {
      language: "Python",
      code: "def push(stack, value):\n    stack.append(value)\n",
      explanation: "本地演示代码：用列表模拟栈。",
      analysis: "复杂度：入栈 O(1)，空间 O(n)。",
      variants: [{ name: "基础版", description: "列表实现" }]
    }
  );
}

export async function generateProject(caseName: string): Promise<ProjectGenerateResponse> {
  return postJson<ProjectGenerateResponse>(
    "/api/project/generate",
    { user_id: "demo-user", case_name: caseName, difficulty: "中等" },
    { project: demoChatResponse.mode_result.project ?? {} }
  );
}

export async function generateResources(message: string): Promise<GenerateResponse> {
  try {
    const response = await fetch(`${API_BASE}/api/generate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message })
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return (await response.json()) as GenerateResponse;
  } catch {
    return demoResult;
  }
}

export async function submitAssessment(answers: AssessmentAnswer[]): Promise<AssessmentReport> {
  try {
    const response = await fetch(`${API_BASE}/api/assessment/submit`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ answers })
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return (await response.json()) as AssessmentReport;
  } catch {
    const correct = new Set(demoResult.resources.exercises.map((exercise) => exercise.answer));
    const score = answers.filter((answer) => correct.has(answer.answer)).length;
    return {
      score,
      total: answers.length,
      updated_weak_points: ["模型评估"],
      feedback: "后端不可用时显示本地测评反馈。"
    };
  }
}
