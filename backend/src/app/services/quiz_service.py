from app.models.schemas import QuizQuestion
from app.repositories.sqlite_store import SQLiteStore


class QuizService:
    def __init__(self, store: SQLiteStore):
        self.store = store

    def generate(self, user_id: str, knowledge_point: str, difficulty: str, count: int) -> list[QuizQuestion]:
        templates = [
            ("single_choice", f"{knowledge_point}最需要关注的基本操作复杂度是什么？", ["O(1)", "O(log n)", "O(n)", "O(n^2)"], "O(n)"),
            ("true_false", f"{knowledge_point}的代码实现不需要考虑边界条件。", ["正确", "错误"], "错误"),
            ("fill_blank", f"{knowledge_point}学习中常见的分析指标是____。", [], "时间复杂度"),
            ("short_answer", f"简述{knowledge_point}在课程考试中的一个高频易错点。", [], "边界条件与操作步骤"),
            ("code", f"写出{knowledge_point}一个核心操作的伪代码。", [], "给出初始化、判断、更新三个步骤"),
        ]
        questions = [
            QuizQuestion(
                id=f"{user_id}-{knowledge_point}-{index}",
                question=question,
                type=qtype,
                knowledge_point=knowledge_point,
                difficulty=difficulty,
                options=options,
                answer=answer,
                explanation=f"本题考查{knowledge_point}的核心概念和常见错误，解析需自洽地说明操作过程。",
                common_mistakes=["忽略空结构", "混淆下标或指针更新", "只背结论不分析复杂度"],
            )
            for index, (qtype, question, options, answer) in enumerate(templates[: max(1, min(count, 5))], start=1)
        ]
        self.store.save_questions(user_id, questions)
        return questions

    def submit(self, user_id: str, question_id: str, answer: str) -> tuple[QuizQuestion, bool]:
        question = self.store.get_question(question_id)
        if not question:
            question = self.generate(user_id, "链表", "入门", 1)[0]
        is_correct = answer.strip() == question.answer.strip()
        self.store.save_quiz_record(user_id, question.id, answer, is_correct)
        return question, is_correct
