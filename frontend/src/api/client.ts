import { demoResult } from "../data/demo";
import type { GenerateResponse } from "../types";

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
