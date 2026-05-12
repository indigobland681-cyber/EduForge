import type { ChatResponse } from "../types";

export const demoChatResponse: ChatResponse = {
  conversation_id: "conv-demo",
  message: {
    role: "assistant",
    content:
      "## 链表学习引导\n\n链表适合用“画指针变化”的方式理解。先确认结点结构，再分析插入、删除时前驱结点和目标结点如何变化。\n\n### 易错点\n- 忘记处理空链表\n- 删除头结点时没有更新 head\n- 指针更新顺序错误\n\n### 下一步\n建议先做 3 道边界条件题，再写单链表插入代码。"
  },
  profile: {
    user_id: "demo-user",
    current_subject: "数据结构",
    current_knowledge_point: "链表",
    learning_goals: ["课程复习", "专项训练"],
    level: "入门",
    weak_points: ["边界条件", "指针"],
    common_mistakes: ["删除头结点忘记更新 head"],
    mastered: ["顺序表"],
    stage: "复习",
    explanation_preference: "例子驱动",
    recent_records: ["关注知识点：链表", "链表答题错误"],
    interests: ["代码实现"]
  },
  mode_result: {
    mode: "course_doc",
    title: "链表课程讲解",
    content_markdown:
      "## 链表\n\n### 概念\n链表通过指针或引用把结点连接起来。\n\n### 原理\n插入和删除的关键是保存前驱结点，并按正确顺序更新链接。\n\n### 考点\n头插、尾插、删除指定结点、反转链表、复杂度分析。",
    questions: [
      {
        id: "demo-q1",
        question: "删除单链表头结点时，最关键的操作是什么？",
        type: "single_choice",
        knowledge_point: "链表",
        difficulty: "入门",
        options: ["释放全部结点", "更新 head 指向下一个结点", "排序链表", "创建双链表"],
        answer: "更新 head 指向下一个结点",
        explanation: "头结点变化会影响链表入口，必须更新 head。",
        common_mistakes: ["只删除结点但没有更新 head"]
      }
    ],
    mindmap: {
      title: "链表",
      summary: "链表知识框架",
      importance: "high",
      related_topics: ["顺序表", "栈"],
      children: [
        { title: "单链表", summary: "结点和 next 指针", importance: "medium", related_topics: [], children: [] },
        { title: "边界条件", summary: "空表、头结点、尾结点", importance: "high", related_topics: [], children: [] }
      ]
    },
    code: "class Node:\n    def __init__(self, val):\n        self.val = val\n        self.next = None\n",
    analysis: "复杂度：按值查找 O(n)，头插 O(1)。",
    project: {
      name: "表达式求值器",
      difficulty: "中等",
      modules: [
        { name: "词法扫描", description: "把表达式拆成数字和运算符" },
        { name: "双栈求值", description: "使用操作数栈和运算符栈" }
      ]
    }
  },
  recommendations: [
    { id: "rec-1", question: "针对我的薄弱点边界条件应该怎么补？", mode: "course_doc", reason: "结合画像生成" },
    { id: "rec-2", question: "用一个例题演示链表删除头结点", mode: "course_doc", reason: "结合当前知识点生成" },
    { id: "rec-3", question: "给我 5 道链表专项训练题", mode: "quiz", reason: "引导下一步练习" }
  ],
  safety: {
    passed: true,
    risk_level: "low",
    notes: ["学术内容优先结构化表达。"]
  }
};
