from app.llm.base import LLMProvider
from app.models.schemas import CodeLab, CourseContext, Exercise, ReadingItem, ResourceBundle, StudentProfile


class ResourceAgent:
    def __init__(self, llm_provider: LLMProvider | None = None):
        self.llm_provider = llm_provider

    def generate(self, profile: StudentProfile, context: CourseContext) -> ResourceBundle:
        topic = context.topic
        weak = "、".join(profile.weak_points) if profile.weak_points else "课程基础"
        explanation = self._template_explanation(profile, context, weak)
        if self.llm_provider:
            try:
                generated = self.llm_provider.complete(self._build_explanation_prompt(profile, context, weak)).strip()
                if generated:
                    explanation = generated
            except Exception:
                explanation = self._template_explanation(profile, context, weak)

        mindmap = (
            "mindmap\n"
            f"  root(({topic.name}))\n"
            "    监督学习\n"
            "    模型评估\n"
            "      准确率\n"
            "      过拟合\n"
            "    代码实验"
        )
        exercises = [
            Exercise(
                question="为什么机器学习需要划分训练集和测试集？",
                options=["提高代码速度", "评估泛化能力", "减少特征数量", "替代数据清洗"],
                answer="评估泛化能力",
                explanation="测试集用于估计模型面对未见样本时的表现。",
                difficulty="入门",
                knowledge_point="模型评估",
            ),
            Exercise(
                question="当训练集效果很好但测试集效果差时，通常说明什么？",
                options=["欠拟合", "过拟合", "数据缺失", "无监督学习"],
                answer="过拟合",
                explanation="过拟合表示模型记住了训练数据细节，泛化能力不足。",
                difficulty="中等",
                knowledge_point="过拟合",
            ),
        ]
        readings = [
            ReadingItem(
                title="机器学习基础复习关键词",
                source_type="课程教材与公开课",
                keywords=["监督学习", "模型评估", "过拟合", "交叉验证"],
                note="优先对照课程教材确认术语定义。",
            )
        ]
        code_lab = CodeLab(
            title="观察训练集与测试集表现差异",
            task="使用一个小型分类数据集，比较不同模型复杂度下的准确率变化。",
            starter_code=(
                "from sklearn.datasets import load_iris\n"
                "from sklearn.model_selection import train_test_split\n\n"
                "data = load_iris()\n"
                "X_train, X_test, y_train, y_test = train_test_split(\n"
                "    data.data, data.target, test_size=0.3, random_state=42\n"
                ")\n"
                "print(X_train.shape, X_test.shape)\n"
            ),
            expected_observation="测试集表现比训练集更能反映模型泛化能力。",
        )
        return ResourceBundle(
            topic=topic.name,
            explanation_markdown=explanation,
            mindmap_mermaid=mindmap,
            exercises=exercises,
            readings=readings,
            code_lab=code_lab,
        )

    def _build_explanation_prompt(self, profile: StudentProfile, context: CourseContext, weak: str) -> str:
        topic = context.topic
        return (
            "请为《人工智能导论》课程生成一份 Markdown 学习讲解。\n"
            f"主题：{topic.name}\n"
            f"章节：{topic.chapter}\n"
            f"知识点：{'、'.join(topic.knowledge_points)}\n"
            f"学生基础：{profile.knowledge_level}\n"
            f"薄弱点：{weak}\n"
            f"学习目标：{'、'.join(profile.goals) or '课程复习'}\n"
            "要求：结构清晰、适合课堂复习、避免编造引用，长度控制在 600 字以内。"
        )

    def _template_explanation(self, profile: StudentProfile, context: CourseContext, weak: str) -> str:
        topic = context.topic
        return (
            f"## {topic.name}\n\n"
            f"这份讲解面向{profile.knowledge_level}学生，重点补齐{weak}。\n\n"
            "- 先区分训练集与测试集。\n"
            "- 再理解模型评估为什么不能只看训练效果。\n"
            "- 最后用一个小型 Python 实验观察过拟合。"
        )
