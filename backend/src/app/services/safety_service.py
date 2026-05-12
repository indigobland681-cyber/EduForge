from app.models.schemas import SafetyCheckResult


class SafetyService:
    def check(self, text: str) -> SafetyCheckResult:
        blocked = ["攻击", "木马", "作弊脚本", "代写论文", "绕过考试"]
        hits = [word for word in blocked if word in text]
        if hits:
            return SafetyCheckResult(passed=False, risk_level="high", notes=[f"请求包含不合规内容：{', '.join(hits)}"])
        notes = ["学术内容将优先结构化表达；涉及不确定来源时会提示可能不准确。"]
        return SafetyCheckResult(passed=True, risk_level="low", notes=notes)
