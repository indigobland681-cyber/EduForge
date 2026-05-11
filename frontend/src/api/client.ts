import { demoResult } from "../data/demo";
import type { AssessmentAnswer, AssessmentReport, GenerateResponse } from "../types";

const API_BASE = "http://127.0.0.1:8000";

export async function generateResources(message: string): Promise<GenerateResponse> {
  try {
    const response = await fetch(`${API_BASE}/api/generate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message })
    });
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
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
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    return (await response.json()) as AssessmentReport;
  } catch {
    const correct = new Set(demoResult.resources.exercises.map((exercise) => exercise.answer));
    const score = answers.filter((answer) => correct.has(answer.answer)).length;
    return {
      score,
      total: answers.length,
      updated_weak_points: ["概率基础", "模型评估"],
      feedback: "系统会增加模型评估与过拟合的图示讲解和练习。"
    };
  }
}
