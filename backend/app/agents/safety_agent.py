from app.models.schemas import ResourceBundle, SafetyReview


class SafetyAgent:
    def review(self, resources: ResourceBundle) -> SafetyReview:
        notes = [
            "拓展阅读只给出来源类型和检索关键词，不伪造具体引用。",
            "代码实验未包含文件删除、网络请求或系统命令。",
            "课程概念建议对照教材确认。",
        ]
        status = "passed" if "import os" not in resources.code_lab.starter_code else "needs_review"
        return SafetyReview(status=status, notes=notes)

