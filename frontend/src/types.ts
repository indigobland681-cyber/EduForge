export type AgentStatus = "pending" | "running" | "completed" | "needs_review" | "failed";

export interface StudentProfile {
  id: string;
  knowledge_level: string;
  goals: string[];
  weak_points: string[];
  cognitive_style: string;
  practice_preference: string;
  time_budget: {
    hours_per_week: number | null;
    deadline: string | null;
  };
  feedback_history: string[];
}

export interface AgentStep {
  agent: string;
  status: AgentStatus;
  summary: string;
  input_summary?: string | null;
  output_summary?: string | null;
}

export interface ResourceBundle {
  topic: string;
  explanation_markdown: string;
  mindmap_mermaid: string;
  exercises: Array<{
    question: string;
    options: string[];
    answer: string;
    explanation: string;
    difficulty: string;
    knowledge_point: string;
  }>;
  readings: Array<{
    title: string;
    source_type: string;
    keywords: string[];
    note: string;
  }>;
  code_lab: {
    title: string;
    task: string;
    starter_code: string;
    expected_observation: string;
  };
}

export interface LearningPath {
  nodes: Array<{
    topic: string;
    duration_minutes: number;
    prerequisites: string[];
    resources: string[];
    practice: string;
    mastery_standard: string;
  }>;
}

export interface SafetyReview {
  status: "passed" | "needs_review";
  notes: string[];
}

export interface GenerateResponse {
  profile: StudentProfile;
  run: {
    run_id: string;
    status: string;
    steps: AgentStep[];
  };
  resources: ResourceBundle;
  learning_path: LearningPath;
  safety: SafetyReview;
}

export interface AssessmentAnswer {
  question_id: string;
  answer: string;
}

export interface AssessmentReport {
  score: number;
  total: number;
  updated_weak_points: string[];
  feedback: string;
}
