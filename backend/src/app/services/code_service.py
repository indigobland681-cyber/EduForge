from app.models.schemas import CodeExplainResponse


class CodeService:
    def explain(self, knowledge_point: str, language: str, code: str | None = None) -> CodeExplainResponse:
        if language == "C++":
            sample = code or (
                "#include <bits/stdc++.h>\n"
                "using namespace std;\n\n"
                "void dfs(int u, vector<vector<int>>& g, vector<int>& vis) {\n"
                "    vis[u] = 1;\n"
                "    for (int v : g[u]) if (!vis[v]) dfs(v, g, vis);\n"
                "}\n"
            )
        else:
            sample = code or (
                "def preorder(root):\n"
                "    if root is None:\n"
                "        return []\n"
                "    return [root.val] + preorder(root.left) + preorder(root.right)\n"
            )
        return CodeExplainResponse(
            language=language,
            code=sample,
            explanation=f"这段代码围绕{knowledge_point}展开，先处理空结构或访问标记，再递归/迭代推进核心操作。",
            analysis=f"复杂度：时间复杂度通常为 O(n)，因为每个元素或结点访问一次；空间复杂度取决于递归深度或辅助结构。",
            variants=[
                {"name": "基础版", "description": "直接递归或顺序模拟，适合入门理解。"},
                {"name": "进阶版", "description": "改为迭代、加入异常处理或泛型封装，适合项目实战。"},
            ],
        )
