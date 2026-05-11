import type { GenerateResponse } from "../types";

export const demoResult: GenerateResponse = {
  profile: {
    id: "profile_demo_001",
    knowledge_level: "入门",
    goals: ["考试复习", "理解机器学习基础"],
    weak_points: ["概率基础", "模型评估"],
    cognitive_style: "案例型",
    practice_preference: "混合练习",
    time_budget: {
      hours_per_week: 6,
      deadline: null
    },
    feedback_history: []
  },
  run: {
    run_id: "run_demo_001",
    status: "completed",
    steps: [
      { agent: "画像智能体", status: "completed", summary: "识别学生画像", output_summary: "入门，薄弱点：概率基础" },
      { agent: "课程理解智能体", status: "completed", summary: "匹配课程知识点", output_summary: "机器学习基础" },
      { agent: "资源生成智能体", status: "completed", summary: "生成 5 类学习资源", output_summary: "讲解、导图、练习、阅读、实验" },
      { agent: "路径规划智能体", status: "completed", summary: "生成个性化学习路径", output_summary: "3 个路径节点" },
      { agent: "评估反馈智能体", status: "completed", summary: "准备测评反馈规则", output_summary: "答题后更新画像" },
      { agent: "安全校验智能体", status: "completed", summary: "检查生成内容可信性", output_summary: "passed" }
    ]
  },
  resources: {
    topic: "机器学习基础",
    explanation_markdown:
      "## 机器学习基础\n\n这份讲解面向入门学生，重点补齐概率基础与模型评估。\n\n- 先区分训练集与测试集。\n- 再理解模型评估为什么不能只看训练效果。\n- 最后用 Python 实验观察过拟合。",
    mindmap_mermaid:
      "mindmap\n  root((机器学习基础))\n    监督学习\n    模型评估\n      准确率\n      过拟合\n    代码实验",
    exercises: [
      {
        question: "为什么机器学习需要划分训练集和测试集？",
        options: ["提高代码速度", "评估泛化能力", "减少特征数量", "替代数据清洗"],
        answer: "评估泛化能力",
        explanation: "测试集用于估计模型面对未见样本时的表现。",
        difficulty: "入门",
        knowledge_point: "模型评估"
      },
      {
        question: "训练集效果很好但测试集效果差，通常说明什么？",
        options: ["欠拟合", "过拟合", "数据缺失", "无监督学习"],
        answer: "过拟合",
        explanation: "过拟合表示模型记住了训练数据细节，泛化能力不足。",
        difficulty: "中等",
        knowledge_point: "过拟合"
      }
    ],
    readings: [
      {
        title: "机器学习基础复习关键词",
        source_type: "课程教材与公开课",
        keywords: ["监督学习", "模型评估", "过拟合", "交叉验证"],
        note: "优先对照课程教材确认术语定义。"
      }
    ],
    code_lab: {
      title: "观察训练集与测试集表现差异",
      task: "使用一个小型分类数据集，比较不同模型复杂度下的准确率变化。",
      starter_code:
        "from sklearn.datasets import load_iris\nfrom sklearn.model_selection import train_test_split\n\ndata = load_iris()\nX_train, X_test, y_train, y_test = train_test_split(data.data, data.target, test_size=0.3, random_state=42)\nprint(X_train.shape, X_test.shape)",
      expected_observation: "测试集表现比训练集更能反映模型泛化能力。"
    }
  },
  learning_path: {
    nodes: [
      {
        topic: "概率基础快速补齐",
        duration_minutes: 120,
        prerequisites: [],
        resources: ["讲解文档"],
        practice: "完成 2 道概念题",
        mastery_standard: "能解释概率在模型评估中的作用"
      },
      {
        topic: "机器学习基础",
        duration_minutes: 120,
        prerequisites: ["概率基础"],
        resources: ["讲解文档", "思维导图"],
        practice: "完成资源包中的选择题",
        mastery_standard: "能区分训练集、测试集和过拟合"
      },
      {
        topic: "代码实验复盘",
        duration_minutes: 120,
        prerequisites: ["机器学习基础"],
        resources: ["观察训练集与测试集表现差异"],
        practice: "运行 Python 代码并记录观察",
        mastery_standard: "能根据实验结果解释泛化能力"
      }
    ]
  },
  safety: {
    status: "passed",
    notes: [
      "拓展阅读只给出来源类型和检索关键词，不伪造具体引用。",
      "代码实验未包含文件删除、网络请求或系统命令。",
      "课程概念建议对照教材确认。"
    ]
  }
};
