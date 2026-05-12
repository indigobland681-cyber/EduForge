from app.models.schemas import MindMapGenerateResponse, MindMapNode


class MindMapService:
    def generate(self, knowledge_point: str, scope: str = "knowledge_point") -> MindMapGenerateResponse:
        children = {
            "链表": ["单链表", "双链表", "循环链表", "插入删除", "边界条件"],
            "栈": ["顺序栈", "链栈", "表达式求值", "括号匹配", "递归模拟"],
            "树": ["二叉树", "遍历", "线索二叉树", "哈夫曼树", "二叉排序树"],
            "图": ["存储结构", "DFS", "BFS", "最短路径", "最小生成树"],
            "排序": ["插入排序", "交换排序", "选择排序", "归并排序", "堆排序"],
        }.get(knowledge_point, ["概念", "存储结构", "基本操作", "复杂度", "易错点"])
        root = MindMapNode(
            title=knowledge_point,
            summary=f"{knowledge_point}的课程知识框架",
            importance="high",
            related_topics=["复杂度分析", "代码实现"],
            children=[
                MindMapNode(title=item, summary=f"{knowledge_point}中的{item}", importance="medium")
                for item in children
            ],
        )
        return MindMapGenerateResponse(mindmap=root, markdown_tree=self.to_markdown(root))

    def to_markdown(self, node: MindMapNode, depth: int = 0) -> str:
        line = f"{'  ' * depth}- {node.title}: {node.summary}".rstrip()
        return "\n".join([line, *[self.to_markdown(child, depth + 1) for child in node.children]])
