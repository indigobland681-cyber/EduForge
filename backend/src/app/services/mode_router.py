from app.models.schemas import LearningProfile, ModeResult, StudyMode
from app.services.code_service import CodeService
from app.services.mindmap_service import MindMapService
from app.services.project_service import ProjectService
from app.services.quiz_service import QuizService


class ModeRouter:
    def __init__(self, quiz_service: QuizService):
        self.quiz_service = quiz_service
        self.mindmap_service = MindMapService()
        self.code_service = CodeService()
        self.project_service = ProjectService()

    def generate(self, user_id: str, mode: StudyMode, profile: LearningProfile, message: str, answer_markdown: str) -> ModeResult:
        topic = profile.current_knowledge_point
        if mode == "mindmap":
            mindmap = self.mindmap_service.generate(topic).mindmap
            return ModeResult(mode=mode, title=f"{topic}思维导图", mindmap=mindmap)
        if mode == "quiz":
            questions = self.quiz_service.generate(user_id, topic, profile.level, 5)
            return ModeResult(mode=mode, title=f"{topic}专项题库", questions=questions)
        if mode == "code":
            code = self.code_service.explain(topic if topic != "树" else "二叉树遍历", "Python")
            return ModeResult(mode=mode, title=f"{topic}代码辅导", code=code.code, analysis=code.analysis, content_markdown=code.explanation)
        if mode == "project":
            project = self.project_service.generate("表达式求值器" if "表达式" in message or topic == "栈" else "学生成绩管理系统", "中等").project
            return ModeResult(mode=mode, title=project["name"], project=project, content_markdown=project["background"])
        return ModeResult(mode=mode, title=f"{topic}课程讲解", content_markdown=answer_markdown)
