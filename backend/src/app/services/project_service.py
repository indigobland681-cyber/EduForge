from app.models.schemas import ProjectGenerateResponse


class ProjectService:
    def generate(self, case_name: str, difficulty: str) -> ProjectGenerateResponse:
        knowledge = {
            "表达式求值器": ["栈", "串", "优先级处理"],
            "停车场管理系统": ["栈", "队列", "模拟"],
            "最短路径演示系统": ["图", "Dijkstra", "路径恢复"],
        }.get(case_name, ["线性表", "查找", "排序"])
        project = {
            "name": case_name,
            "difficulty": difficulty,
            "background": f"{case_name}用于把数据结构知识落到一个可演示的小型项目。",
            "goals": ["完成核心数据结构设计", "实现可运行样例", "能够解释复杂度和扩展点"],
            "knowledge_points": knowledge,
            "modules": [
                {"name": "数据模型", "description": "定义核心实体和存储结构"},
                {"name": "核心算法", "description": "实现插入、删除、查询或路径计算"},
                {"name": "交互入口", "description": "提供命令行或 Web 调用入口"},
            ],
            "code_structure": ["models/", "services/", "main.py", "tests/"],
            "steps": ["梳理需求", "设计数据结构", "实现核心操作", "补充测试", "准备演示说明"],
            "sample_code": "class Stack:\n    def __init__(self):\n        self.items = []\n",
            "extensions": ["增加可视化", "保存历史记录", "加入性能对比"],
        }
        return ProjectGenerateResponse(project=project)
