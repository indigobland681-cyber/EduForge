from app.models.schemas import LearningProfile, RecommendationItem, StudyMode


class RecommendationService:
    def generate(self, profile: LearningProfile, mode: StudyMode) -> list[RecommendationItem]:
        topic = profile.current_knowledge_point
        base = {
            "course_doc": [
                f"{topic}的核心定义和易错点是什么？",
                f"能用一个考试例题讲解{topic}吗？",
                f"{topic}和相邻知识点有什么联系？",
            ],
            "mindmap": [
                f"把{topic}按课程章节展开成导图",
                f"导出{topic}的 Markdown 树状笔记",
                f"{topic}有哪些高频考点分支？",
            ],
            "quiz": [
                f"给我 5 道{topic}专项训练题",
                f"根据我的错题再出 3 道相似题",
                f"把{topic}题目难度提高一档",
            ],
            "code": [
                f"用 Python 写一个{topic}基础实现",
                f"解释这段{topic}代码的时间复杂度",
                f"给出{topic}的基础版和进阶版解法",
            ],
            "project": [
                f"用{topic}设计一个小项目案例",
                "生成表达式求值器的模块拆解",
                "给我一个适合课程设计展示的项目扩展方向",
            ],
        }[mode]
        if profile.weak_points:
            base.insert(0, f"针对我的薄弱点 {profile.weak_points[-1]} 应该怎么补？")
        return [
            RecommendationItem(id=f"rec-{mode}-{index}", question=question, mode=mode, reason="结合当前模式、知识点和学习画像生成")
            for index, question in enumerate(base[:5], start=1)
        ]
