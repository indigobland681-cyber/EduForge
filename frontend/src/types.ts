export type StudyMode = "course_doc" | "mindmap" | "quiz" | "code" | "project";

export interface LearningProfile {
  user_id: string;
  current_subject: string;
  current_knowledge_point: string;
  learning_goals: string[];
  level: string;
  weak_points: string[];
  common_mistakes: string[];
  mastered: string[];
  stage: string;
  explanation_preference: string;
  recent_records: string[];
  interests: string[];
}

export interface ChatMessage {
  role: "user" | "assistant" | "system";
  content: string;
}

export interface RecommendationItem {
  id: string;
  question: string;
  mode: StudyMode;
  reason: string;
}

export interface SafetyCheckResult {
  passed: boolean;
  risk_level: "low" | "medium" | "high";
  notes: string[];
}

export interface MindMapNode {
  title: string;
  summary: string;
  importance: "low" | "medium" | "high";
  related_topics: string[];
  children: MindMapNode[];
}

export interface QuizQuestion {
  id: string;
  question: string;
  type: "single_choice" | "true_false" | "fill_blank" | "short_answer" | "code";
  knowledge_point: string;
  difficulty: string;
  options: string[];
  answer: string;
  explanation: string;
  common_mistakes: string[];
}

export interface ModeResult {
  mode: StudyMode;
  title: string;
  content_markdown: string;
  mindmap?: MindMapNode | null;
  questions: QuizQuestion[];
  code: string;
  analysis: string;
  project?: Record<string, unknown> | null;
}

export interface ChatResponse {
  conversation_id: string;
  message: ChatMessage;
  profile: LearningProfile;
  mode_result: ModeResult;
  recommendations: RecommendationItem[];
  safety: SafetyCheckResult;
}

export interface ConversationSummary {
  id: string;
  title: string;
  subject: string;
  mode: StudyMode;
  updated_at: string;
}

export interface ConversationDetail {
  id: string;
  messages: ChatMessage[];
}

export interface CodeExplainResponse {
  language: string;
  code: string;
  explanation: string;
  analysis: string;
  variants: Array<{ name: string; description: string }>;
}

export interface ProjectGenerateResponse {
  project: Record<string, unknown>;
}

export interface QuizSubmitResult {
  question_id: string;
  is_correct: boolean;
  correct_answer: string;
  explanation: string;
  updated_profile: LearningProfile;
}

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
